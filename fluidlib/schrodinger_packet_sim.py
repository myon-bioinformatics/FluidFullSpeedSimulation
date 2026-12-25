"""Discrete free Schrödinger Gaussian-packet samples (still density, no animation).

Samples the vendored ħ = m = 1 packet on the printed x window, accepts that
the discrete norm stays near 1 and that the discrete width grows. Printed
σ labels 0.80 and 1.38 stay video labels. Klein-Gordon is not reused. The
3:2 polyrhythm is not a simulation input. No audio engine.
"""

from __future__ import annotations

from typing import Any

from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_N_X = 211
DEFAULT_LATE_TIME = 2.4
DEFAULT_NORM_TOL = 2e-3
PRINTED_X_MIN = -10.5
PRINTED_X_MAX = 10.5


def _ssis():
    return load_ssis_reference("schrodinger_free_packet")


def _x_grid(n_x: int, x_min: float, x_max: float) -> list[float]:
    if n_x < 3:
        raise ValueError("n_x must be at least 3")
    span = x_max - x_min
    return [x_min + span * i / (n_x - 1) for i in range(n_x)]


def _trapz(xs: list[float], ys: list[float]) -> float:
    total = 0.0
    for i in range(1, len(xs)):
        total += 0.5 * (ys[i] + ys[i - 1]) * (xs[i] - xs[i - 1])
    return total


def packet_slice(
    time_s: float,
    *,
    n_x: int = DEFAULT_N_X,
    sigma0: float | None = None,
) -> dict[str, Any]:
    """Discrete ρ samples and trapezoid moments on the printed x window."""
    ref = _ssis()
    t = validate_finite(time_s, "time_s")
    n_x = validate_positive_int(n_x, "n_x")
    facts = ref.schrodinger_packet_display_facts()
    sig0 = facts["sigma_start_label"] if sigma0 is None else validate_finite(
        sigma0, "sigma0", positive=True)
    xs = _x_grid(n_x, facts["x_axis_min"], facts["x_axis_max"])
    rows = [ref.free_gaussian_packet(x, t, sigma0=sig0) for x in xs]
    rho = [row["rho"] for row in rows]
    norm = _trapz(xs, rho)
    mass = norm if norm > 0.0 else 1.0
    mean = _trapz(xs, [x * p for x, p in zip(xs, rho)]) / mass
    second = _trapz(xs, [((x - mean) ** 2) * p for x, p in zip(xs, rho)]) / mass
    width = second ** 0.5
    closed = ref.free_gaussian_packet_width(t, sigma0=sig0)
    return {
        "time_s": t,
        "sigma0": sig0,
        "xs": xs,
        "rho": rho,
        "re": [row["re"] for row in rows],
        "im": [row["im"] for row in rows],
        "discrete_norm": norm,
        "discrete_width": width,
        "closed_width": closed["sigma"],
        "printed_width": closed["printed_sigma"],
        "n_x": n_x,
    }


def simulate_schrodinger_packet(
    *,
    n_x: int = DEFAULT_N_X,
    late_time: float = DEFAULT_LATE_TIME,
) -> dict[str, Any]:
    """Accept discrete norm near 1 and width growth of the free packet."""
    ref = _ssis()
    n_x = validate_positive_int(n_x, "n_x")
    late = validate_finite(late_time, "late_time", positive=True)
    facts = ref.schrodinger_packet_display_facts()
    start = packet_slice(0.0, n_x=n_x)
    end = packet_slice(late, n_x=n_x)
    return {
        "n_x": n_x,
        "late_time": late,
        "start": start,
        "end": end,
        "start_norm_near_one": abs(start["discrete_norm"] - 1.0) < DEFAULT_NORM_TOL,
        "end_norm_near_one": abs(end["discrete_norm"] - 1.0) < DEFAULT_NORM_TOL,
        "width_grew": end["discrete_width"] > start["discrete_width"],
        "hbar": facts["hbar"],
        "mass": facts["mass"],
        "x_axis_min": facts["x_axis_min"],
        "x_axis_max": facts["x_axis_max"],
        "printed_sigma_formula": facts["printed_sigma_formula"],
        "video_sigma_start_label": facts["sigma_start_label"],
        "video_sigma_end_label": facts["sigma_end_label"],
        "sigma_labels_are_fitted_simulation": facts["sigma_labels_are_fitted_simulation"],
        "polyrhythm_is_physics_input": facts["polyrhythm_is_physics_input"],
        "audio_engine_added": facts["audio_engine_added"],
        "klein_gordon_overloaded": facts["klein_gordon_overloaded"],
        "caption": facts["caption"],
        "animation_played": False,
        "vendor_path": str(ssis_vendor_path("schrodinger_free_packet_reference")),
    }


def density_spatial_record(
    slice_row: dict[str, Any],
    *,
    title: str,
) -> dict[str, Any]:
    """Still probability density versus x."""
    points = list(zip(slice_row["xs"], slice_row["rho"]))
    if len(points) < 2:
        raise ValueError("density still needs at least two samples")
    peak_i = max(range(len(points)), key=lambda i: points[i][1])
    return {
        "title": title,
        "x_title": "x",
        "y_title": "ρ(x,t)=|Ψ|²",
        "anchors": {"峰": points[peak_i]},
        "elements": [{"type": "polyline", "name": "rho", "points": points}],
    }
