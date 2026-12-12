"""Discrete concentric-shell radial integration for Hagen-Poiseuille pipe flow."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


def simulate_poiseuille_radial_profile(
    num_shells: int = 80,
    *,
    radius_m: float = 0.005,
    length_m: float = 1.0,
    viscosity_pa_s: float = 0.0035,
    pressure_drop_pa: float = 1000.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate concentric-shell laminar velocity profile v(r) and total flow rate Q."""
    n_shells = _validate_positive_int(num_shells, "num_shells")
    r_max = _validate_finite(radius_m, "radius_m", positive=True)
    length = _validate_finite(length_m, "length_m", positive=True)
    eta = _validate_finite(viscosity_pa_s, "viscosity_pa_s", positive=True)
    dp = _validate_finite(pressure_drop_pa, "pressure_drop_pa", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dr = r_max / n_shells
    coeff = dp / (4.0 * eta * length)
    q_total = 0.0
    sample_idx = _sample_indices(n_shells - 1, n_samples)
    samples: list[dict[str, float]] = []

    for i in range(n_shells):
        r_mid = (i + 0.5) * dr
        v_r = coeff * (r_max * r_max - r_mid * r_mid)
        dq = 2.0 * math.pi * r_mid * dr * v_r
        q_total += dq
        if i in sample_idx:
            samples.append({"radius_m": r_mid, "velocity_mps": v_r, "shell_flow_m3_s": dq})

    q_exact = (math.pi * (r_max**4) * dp) / (8.0 * eta * length)
    return {
        "num_shells": n_shells,
        "flow_rate_m3_s": q_total,
        "exact_flow_rate_m3_s": q_exact,
        "flow_error_m3_s": abs(q_total - q_exact),
        "v_center_mps": coeff * r_max * r_max,
        "samples": samples,
    }
