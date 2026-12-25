"""Discrete vacuum plane-wave acceptance for c = 1/√(μ₀ε₀).

Samples monochromatic E/B fields that solve the free-space Maxwell wave
relation. Closed-form c is the vendored SSIS Maxwell reference. Standard
library only; no animation or field solvers.
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)
from .ssis_fresnel_afir_bind import load_ssis_reference
from .timeline import transition_rows

DEFAULT_WAVELENGTHS_M = (4.0e-7, 8.0e-7, 3.0e-2)


def _ssis():
    return load_ssis_reference("maxwell_vacuum")


# SSIS CODATA-style vacuum defaults (canonical closed form).
MU0 = _ssis().MU_0
EPS0 = _ssis().EPSILON_0


def vacuum_light_speed(mu0: float = MU0, eps0: float = EPS0) -> float:
    """Return c = 1/√(μ₀ε₀) via the SSIS closed-form reference."""
    # Validate locally so FFSS error names stay (mu0/eps0); SSIS uses epsilon0.
    validate_finite(mu0, "mu0", positive=True)
    validate_finite(eps0, "eps0", positive=True)
    return _ssis().vacuum_light_speed_mps(mu0=mu0, epsilon0=eps0)


def plane_wave_sample(
    x_m: float,
    t_s: float,
    *,
    wavelength_m: float,
    c_mps: float,
    amplitude_v_per_m: float = 1.0,
) -> dict[str, float]:
    """One (x, t) sample of a +x travelling TEM wave with E∥ŷ, B∥ẑ."""
    x = validate_finite(x_m, "x_m")
    t = validate_finite(t_s, "t_s", nonnegative=True)
    lam = validate_finite(wavelength_m, "wavelength_m", positive=True)
    c = validate_finite(c_mps, "c_mps", positive=True)
    e0 = validate_finite(amplitude_v_per_m, "amplitude_v_per_m", positive=True)
    k = 2.0 * math.pi / lam
    omega = c * k
    phase = k * x - omega * t
    e_y = e0 * math.cos(phase)
    b_z = (e0 / c) * math.cos(phase)
    return {
        "x_m": x,
        "t_s": t,
        "wavelength_m": lam,
        "k_per_m": k,
        "omega_rad_s": omega,
        "phase_rad": phase,
        "e_y_v_per_m": e_y,
        "b_z_tesla": b_z,
        "phase_speed_mps": omega / k,
        "e_over_b_mps": abs(e_y / b_z) if b_z != 0.0 else float("inf"),
    }


def simulate_maxwell_vacuum_wave(
    *,
    wavelengths_m: tuple[float, ...] | list[float] | None = None,
    sample_count: int = 8,
    path_samples: int = 64,
    amplitude_v_per_m: float = 1.0,
    mu0: float = MU0,
    eps0: float = EPS0,
    t_s: float = 0.0,
) -> dict[str, Any]:
    """Accept that every sampled wavelength travels at c = 1/√(μ₀ε₀).

    Builds still path samples of E_y(x) and B_z(x) at fixed t. Observations are
    existing path indices only — no mid-point interpolation.
    """
    c = vacuum_light_speed(mu0, eps0)
    waves = tuple(DEFAULT_WAVELENGTHS_M if wavelengths_m is None else wavelengths_m)
    if not waves:
        raise ValueError("wavelengths_m must be nonempty")
    n_path = validate_positive_int(path_samples, "path_samples")
    if n_path < 8:
        raise ValueError("path_samples must be >= 8")
    n_obs = validate_nonnegative_int(sample_count, "sample_count")
    e0 = validate_finite(amplitude_v_per_m, "amplitude_v_per_m", positive=True)
    t0 = validate_finite(t_s, "t_s", nonnegative=True)

    packed = [validate_finite(lam, f"wavelengths_m[{i}]", positive=True)
              for i, lam in enumerate(waves)]
    series = []
    max_phase_speed_error = 0.0
    max_e_over_b_error = 0.0
    max_phase_mismatch = 0.0
    for lam in packed:
        span = 2.0 * lam
        path = []
        for i in range(n_path + 1):
            x = span * (i / n_path)
            path.append(plane_wave_sample(
                x, t0, wavelength_m=lam, c_mps=c, amplitude_v_per_m=e0))
        path = numbered_observations(transition_rows(path, time_key="t_s")["rows"])
        picks = sorted(sample_indices(n_path, n_obs))
        samples = numbered_observations(
            transition_rows([path[i] for i in picks], time_key="t_s")["rows"]
        )
        # |B|~E/c is ~1e-9 T for E~1 V/m; skip near-nulls where the ratio
        # amplifies float noise (keep |E−cB| as the tight in-phase check).
        e_floor = e0 * 0.05
        for row in path:
            max_phase_speed_error = max(
                max_phase_speed_error, abs(row["phase_speed_mps"] - c))
            if abs(row["e_y_v_per_m"]) > e_floor and math.isfinite(row["e_over_b_mps"]):
                max_e_over_b_error = max(
                    max_e_over_b_error, abs(row["e_over_b_mps"] - c) / c)
            # Same cos(kx−ωt) → E_y − c B_z vanishes (in-phase TEM).
            max_phase_mismatch = max(
                max_phase_mismatch, abs(row["e_y_v_per_m"] - c * row["b_z_tesla"]))
        period_s = lam / c
        series.append({
            "wavelength_m": lam,
            "path": path,
            "samples": samples,
            "phase_speed_mps": c,
            "phase_speed_error": 0.0,
            "period_s": period_s,
            "rate_per_s": 1.0 / period_s,
            "axis": "step",
        })

    return {
        "mu0": float(mu0),
        "eps0": float(eps0),
        "c_mps": c,
        "c_formula": "1/sqrt(mu0*eps0)",
        "t_s": t0,
        "amplitude_v_per_m": e0,
        "wavelength_count": len(packed),
        "wavelengths_m": list(packed),
        "series": series,
        "max_phase_speed_error": max_phase_speed_error,
        "max_e_over_b_error": max_e_over_b_error,
        "max_phase_mismatch": max_phase_mismatch,
        "samples": series[0]["samples"] if series else [],
        "axis": "step",
    }


def em_wave_spatial_record(
    res: dict[str, Any] | None = None,
    *,
    series_index: int = 0,
) -> dict[str, Any]:
    """Still ``spatial`` snapshot: propagation axis with E_y and scaled B_z."""
    data = res if res is not None else simulate_maxwell_vacuum_wave(sample_count=0)
    idx = validate_nonnegative_int(series_index, "series_index")
    if idx >= len(data["series"]):
        raise ValueError("series_index out of range")
    path = data["series"][idx]["path"]
    if len(path) < 2:
        raise ValueError("path needs at least two samples")
    c = data["c_mps"]
    e_points = [(row["x_m"], row["e_y_v_per_m"]) for row in path]
    # Plot B×c so both fields share volt/metre vertical units on one figure.
    b_points = [(row["x_m"], row["b_z_tesla"] * c) for row in path]
    lam = data["series"][idx]["wavelength_m"]
    return {
        "title": f"真空中の電磁波（λ={lam:g} m）",
        "x_title": "x / m",
        "y_title": "E_y , c·B_z / V·m⁻¹",
        "anchors": {
            "λ": (lam, 0.0),
            "E": (0.0, 1.0),
            "B": (0.0, 0.0),
        },
        "elements": [
            {"type": "polyline", "name": "E_y", "points": e_points},
            {"type": "polyline", "name": "c·B_z", "points": b_points},
        ],
    }
