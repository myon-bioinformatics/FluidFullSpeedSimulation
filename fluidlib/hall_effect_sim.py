"""Discrete-time RK4 simulation for Hall electric-field buildup to drift equilibrium."""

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


def simulate_hall_charge_buildup(
    duration_s: float = 4.0e-12,
    steps: int = 1000,
    *,
    current_a: float = 0.05,
    bz_tesla: float = 0.8,
    width_m: float = 0.01,
    thickness_m: float = 0.001,
    carrier_density_per_m3: float = 1.0e21,
    carrier_charge_c: float = 1.602176634e-19,
    mobility_m2_per_vs: float = 0.14,
    permittivity_f_per_m: float = 8.8541878128e-12,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate transverse Hall field relaxation eps * dEy/dt = sigma * (vd*Bz - Ey) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    curr = _validate_finite(current_a, "current_a")
    bz = _validate_finite(bz_tesla, "bz_tesla")
    w = _validate_finite(width_m, "width_m", positive=True)
    d = _validate_finite(thickness_m, "thickness_m", positive=True)
    n = _validate_finite(carrier_density_per_m3, "carrier_density_per_m3", positive=True)
    q = _validate_finite(carrier_charge_c, "carrier_charge_c")
    if q == 0.0:
        raise ValueError("carrier_charge_c must be non-zero")
    mu = _validate_finite(mobility_m2_per_vs, "mobility_m2_per_vs", positive=True)
    eps = _validate_finite(permittivity_f_per_m, "permittivity_f_per_m", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    v_drift = curr / (n * abs(q) * w * d)
    e_target = v_drift * bz
    sigma = n * abs(q) * mu
    rate = sigma / eps
    dt = t_end / n_steps
    ey = 0.0

    def _dey(cur_ey: float) -> float:
        return rate * (e_target - cur_ey)

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "hall_field_v_per_m": ey, "hall_voltage_v": ey * w})

    for step in range(1, n_steps + 1):
        k1 = _dey(ey)
        k2 = _dey(ey + 0.5 * dt * k1)
        k3 = _dey(ey + 0.5 * dt * k2)
        k4 = _dey(ey + dt * k3)
        ey += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "hall_field_v_per_m": ey,
                    "hall_voltage_v": ey * w,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "hall_field_v_per_m": ey,
        "hall_voltage_v": ey * w,
        "equilibrium_voltage_v": e_target * w,
        "samples": samples,
    }
