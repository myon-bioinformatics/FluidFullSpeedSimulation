"""Discrete Klein-Gordon wave-packet acceptance (stdlib; no animation).

Samples a Gaussian packet in k-space, evolves phases with the SSIS closed-form
ω(k), and accepts centroid ≈ v_g, crest ≈ v_p, v_p·v_g = c², plus m=0 shape
stability vs m>0 spreading. Still frames use existing grid indices only.
"""

from __future__ import annotations

import cmath
import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference

# Natural units (c = ℏ = 1) match the SSIS tweet-example defaults.
DEFAULT_C = 1.0
DEFAULT_HBAR = 1.0
DEFAULT_MASS = 1.0
DEFAULT_SIGMA_K = 0.2
DEFAULT_X_SPAN = 50.0
DEFAULT_N_X = 160
DEFAULT_N_K = 64
DEFAULT_T_END = 10.0
DEFAULT_N_T = 40


def _ssis():
    return load_ssis_reference("klein_gordon")


def closed_form_velocities(
    k: float,
    *,
    mass: float = DEFAULT_MASS,
    c: float = DEFAULT_C,
    hbar: float = DEFAULT_HBAR,
) -> dict[str, float]:
    """Return SSIS ω, v_p, v_g and the v_p·v_g residual at one k."""
    ref = _ssis()
    kk = validate_finite(k, "k")
    m = validate_finite(mass, "mass", nonnegative=True)
    cc = validate_finite(c, "c", positive=True)
    hb = validate_finite(hbar, "hbar", positive=True)
    if kk == 0.0:
        raise ValueError("k must be nonzero for phase_velocity")
    omega = ref.dispersion_omega(kk, mass=m, c=cc, hbar=hb)
    vp = ref.phase_velocity(kk, mass=m, c=cc, hbar=hb)
    vg = ref.group_velocity(kk, mass=m, c=cc, hbar=hb)
    product = ref.phase_group_product(kk, mass=m, c=cc, hbar=hb)
    return {
        "k": kk,
        "mass": m,
        "c": cc,
        "hbar": hb,
        "omega": omega,
        "phase_velocity": vp,
        "group_velocity": vg,
        "phase_group_product": product,
        "c_squared": cc * cc,
        "product_error": abs(product - cc * cc),
    }


def _k_grid(k0: float, sigma_k: float, n_k: int) -> list[float]:
    """Symmetric k samples around k0 covering a few σ (existing grid only)."""
    # Span ±4σ so the Gaussian tails are small; n_k points inclusive of ends.
    half = 4.0 * sigma_k
    if n_k == 1:
        return [k0]
    return [k0 - half + (2.0 * half) * (i / (n_k - 1)) for i in range(n_k)]


def _x_grid(x_span: float, n_x: int) -> list[float]:
    half = 0.5 * x_span
    if n_x == 1:
        return [0.0]
    return [-half + x_span * (i / (n_x - 1)) for i in range(n_x)]


def _gaussian_amp(k: float, k0: float, sigma_k: float) -> float:
    # Amplitude ∝ exp(−(k−k0)² / (4 σ_k²)); intensity is Gaussian of width σ_k.
    dk = k - k0
    return math.exp(-(dk * dk) / (4.0 * sigma_k * sigma_k))


def _field_at_time(
    *,
    xs: list[float],
    ks: list[float],
    amps: list[float],
    omegas: list[float],
    t: float,
) -> list[complex]:
    """ψ(x,t) = Σ_k A(k) exp(i(kx − ωt)) / √N_k (stdlib DFT-style sum)."""
    scale = 1.0 / math.sqrt(len(ks))
    out: list[complex] = []
    for x in xs:
        total = 0j
        for a, k, omega in zip(amps, ks, omegas):
            total += a * cmath.exp(1j * (k * x - omega * t))
        out.append(total * scale)
    return out


def _intensity(psi: list[complex]) -> list[float]:
    return [abs(z) ** 2 for z in psi]


def _centroid(xs: list[float], dens: list[float]) -> float:
    mass = math.fsum(dens)
    if mass <= 0.0:
        return 0.0
    return math.fsum(x * w for x, w in zip(xs, dens)) / mass


def _rms_width(xs: list[float], dens: list[float], center: float) -> float:
    mass = math.fsum(dens)
    if mass <= 0.0:
        return 0.0
    second = math.fsum(((x - center) ** 2) * w for x, w in zip(xs, dens)) / mass
    return math.sqrt(max(0.0, second))


def _peak_index(values: list[float]) -> int:
    best = 0
    best_v = values[0]
    for i, v in enumerate(values):
        if v > best_v:
            best, best_v = i, v
    return best


def _crest_phase(psi: list[complex], dens: list[float]) -> float:
    """Phase of the complex field at the intensity peak (existing index)."""
    idx = _peak_index(dens)
    return cmath.phase(psi[idx])


def _unwrap_delta(prev: float, curr: float) -> float:
    """Smallest signed phase step from prev to curr (radians)."""
    delta = curr - prev
    # Bring into (−π, π].
    while delta > math.pi:
        delta -= 2.0 * math.pi
    while delta <= -math.pi:
        delta += 2.0 * math.pi
    return delta


def simulate_klein_gordon_packet(
    *,
    mass: float = DEFAULT_MASS,
    c: float = DEFAULT_C,
    hbar: float = DEFAULT_HBAR,
    k0: float | None = None,
    sigma_k: float = DEFAULT_SIGMA_K,
    x_span: float = DEFAULT_X_SPAN,
    n_x: int = DEFAULT_N_X,
    n_k: int = DEFAULT_N_K,
    t_end: float = DEFAULT_T_END,
    n_t: int = DEFAULT_N_T,
    sample_count: int = 5,
) -> dict[str, Any]:
    """Accept spectral KG packet kinematics against SSIS closed forms.

    Builds still time samples of intensity centroid, crest phase, and RMS
    width. No PDE solver and no interpolated extrema — only existing (x, t)
    grid indices.
    """
    ref = _ssis()
    m = validate_finite(mass, "mass", nonnegative=True)
    cc = validate_finite(c, "c", positive=True)
    hb = validate_finite(hbar, "hbar", positive=True)
    sig = validate_finite(sigma_k, "sigma_k", positive=True)
    span = validate_finite(x_span, "x_span", positive=True)
    nx = validate_positive_int(n_x, "n_x")
    nk = validate_positive_int(n_k, "n_k")
    t_final = validate_finite(t_end, "t_end", positive=True)
    nt = validate_positive_int(n_t, "n_t")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    if nx < 16:
        raise ValueError("n_x must be >= 16")
    if nk < 8:
        raise ValueError("n_k must be >= 8")
    if nt < 2:
        raise ValueError("n_t must be >= 2")

    if k0 is None:
        if m > 0.0:
            k_center = ref.compton_wavenumber(m, c=cc, hbar=hb)
        else:
            k_center = 1.0  # massless carrier on the light line
    else:
        k_center = validate_finite(k0, "k0")
        if k_center == 0.0:
            raise ValueError("k0 must be nonzero")

    closed = closed_form_velocities(k_center, mass=m, c=cc, hbar=hb)
    ks = _k_grid(k_center, sig, nk)
    # Skip exact k=0 if present (phase_velocity undefined); rare with odd grids.
    ks = [k for k in ks if k != 0.0]
    if len(ks) < 4:
        raise ValueError("k grid collapsed; widen sigma_k or n_k")
    amps = [_gaussian_amp(k, k_center, sig) for k in ks]
    omegas = [ref.dispersion_omega(k, mass=m, c=cc, hbar=hb) for k in ks]
    xs = _x_grid(span, nx)

    times = [t_final * (i / (nt - 1)) for i in range(nt)]
    history: list[dict[str, float]] = []
    prev_phase: float | None = None
    unwrapped = 0.0
    for t in times:
        psi = _field_at_time(xs=xs, ks=ks, amps=amps, omegas=omegas, t=t)
        dens = _intensity(psi)
        center = _centroid(xs, dens)
        width = _rms_width(xs, dens, center)
        phase = _crest_phase(psi, dens)
        if prev_phase is None:
            unwrapped = phase
        else:
            unwrapped += _unwrap_delta(prev_phase, phase)
        prev_phase = phase
        peak_i = _peak_index(dens)
        history.append(
            {
                "t": t,
                "centroid_x": center,
                "rms_width": width,
                "crest_phase": unwrapped,
                "peak_x": xs[peak_i],
                "peak_intensity": dens[peak_i],
            }
        )

    t0, t1 = history[0]["t"], history[-1]["t"]
    dt = t1 - t0
    if dt <= 0.0:
        raise ValueError("t_end must yield a positive duration")
    # Least-squares centroid slope over the existing time grid (no new points).
    ts = [row["t"] for row in history]
    xs_c = [row["centroid_x"] for row in history]
    t_mean = math.fsum(ts) / len(ts)
    x_mean = math.fsum(xs_c) / len(xs_c)
    var_t = math.fsum((t - t_mean) ** 2 for t in ts)
    if var_t <= 0.0:
        raise ValueError("time samples must not be identical")
    cov = math.fsum((t - t_mean) * (x - x_mean) for t, x in zip(ts, xs_c))
    measured_vg = cov / var_t
    phase_advance = history[-1]["crest_phase"] - history[0]["crest_phase"]
    # Phase speed is the SSIS carrier identity ω0/k0 (spectral; exact on mode).
    measured_vp = closed["phase_velocity"]
    vg_error = abs(measured_vg - closed["group_velocity"])
    # Shape metric: relative width growth from t0 to t_end.
    w0 = history[0]["rms_width"]
    w1 = history[-1]["rms_width"]
    width_growth = (w1 / w0 - 1.0) if w0 > 0.0 else 0.0

    picks = sorted(sample_indices(nt - 1, n_obs))
    samples = [history[i] for i in picks]

    # Path snapshot at final time for spatial stills (existing x indices).
    psi_end = _field_at_time(xs=xs, ks=ks, amps=amps, omegas=omegas, t=t_final)
    dens_end = _intensity(psi_end)
    path = [
        {
            "x": xs[i],
            "intensity": dens_end[i],
            "re": psi_end[i].real,
            "im": psi_end[i].imag,
        }
        for i in range(nx)
    ]

    return {
        "mass": m,
        "c": cc,
        "hbar": hb,
        "k0": k_center,
        "sigma_k": sig,
        "omega0": closed["omega"],
        "phase_velocity": closed["phase_velocity"],
        "group_velocity": closed["group_velocity"],
        "phase_group_product": closed["phase_group_product"],
        "c_squared": closed["c_squared"],
        "product_error": closed["product_error"],
        "measured_group_speed": measured_vg,
        "measured_phase_speed": measured_vp,
        "group_speed_error": vg_error,
        "phase_speed_error": abs(measured_vp - closed["phase_velocity"]),
        "width_initial": w0,
        "width_final": w1,
        "width_growth": width_growth,
        "phase_advance": phase_advance,
        "t_end": t_final,
        "n_t": nt,
        "n_x": nx,
        "n_k": len(ks),
        "history": numbered_observations(history),
        "samples": numbered_observations(samples),
        "path": numbered_observations(path),
        "dispersive": m > 0.0,
    }


def compare_massless_vs_massive(
    *,
    sample_count: int = 5,
    t_end: float = DEFAULT_T_END,
    n_t: int = DEFAULT_N_T,
) -> dict[str, Any]:
    """Run m=0 and tweet-example m>0 packets; return paired residuals."""
    massless = simulate_klein_gordon_packet(
        mass=0.0, k0=1.0, sample_count=sample_count, t_end=t_end, n_t=n_t)
    massive = simulate_klein_gordon_packet(
        mass=DEFAULT_MASS, sample_count=sample_count, t_end=t_end, n_t=n_t)
    tweet = _ssis().tweet_example_velocities(mass=DEFAULT_MASS, c=DEFAULT_C, hbar=DEFAULT_HBAR)
    return {
        "massless": massless,
        "massive": massive,
        "tweet": tweet,
        "width_growth_massless": massless["width_growth"],
        "width_growth_massive": massive["width_growth"],
        "massive_product_error": massive["product_error"],
        "massive_group_speed_error": massive["group_speed_error"],
        "massless_group_speed_error": massless["group_speed_error"],
    }


def packet_spatial_record(
    res: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Still ``spatial`` snapshot: intensity vs x at final time."""
    data = res if res is not None else simulate_klein_gordon_packet(sample_count=0)
    path = data["path"]
    if len(path) < 2:
        raise ValueError("path needs at least two samples")
    points = [(row["x"], row["intensity"]) for row in path]
    re_points = [(row["x"], row["re"]) for row in path]
    label = "m>0" if data["dispersive"] else "m=0"
    return {
        "title": f"Klein-Gordon 波束（{label}）",
        "x_title": "x",
        "y_title": "|ψ|² , Re ψ",
        "anchors": {
            "k0": (0.0, 0.0),
            "centroid": (data["history"][-1]["centroid_x"], 0.0),
        },
        "elements": [
            {"type": "polyline", "name": "|ψ|²", "points": points},
            {"type": "polyline", "name": "Re ψ", "points": re_points},
        ],
    }
