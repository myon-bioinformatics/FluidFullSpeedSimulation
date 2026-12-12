"""Discrete-time Velocity Verlet simulation for a dielectric slab pulled into a capacitor."""

import math
from typing import Any

EPSILON_0 = 8.8541878128e-12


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


def simulate_dielectric_slab_motion(
    duration_s: float = 0.5,
    steps: int = 2000,
    *,
    mass_kg: float = 0.1,
    charge_c: float = 1.0e-6,
    plate_length_m: float = 0.2,
    plate_width_m: float = 0.1,
    gap_m: float = 0.005,
    rel_permittivity: float = 4.0,
    x0_m: float = 0.02,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dielectric slab motion at constant charge Q via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    q = _validate_finite(charge_c, "charge_c")
    length = _validate_finite(plate_length_m, "plate_length_m", positive=True)
    width = _validate_finite(plate_width_m, "plate_width_m", positive=True)
    gap = _validate_finite(gap_m, "gap_m", positive=True)
    eps_r = _validate_finite(rel_permittivity, "rel_permittivity", positive=True)
    if eps_r < 1.0:
        raise ValueError("rel_permittivity must be >= 1")
    x = _validate_finite(x0_m, "x0_m", nonnegative=True)
    if x > length:
        raise ValueError("x0_m must be <= plate_length_m")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    c_per_m = (EPSILON_0 * width) / gap
    dc_dx = c_per_m * (eps_r - 1.0)
    dt = t_end / n_steps
    v = 0.0

    def _cap(px: float) -> float:
        px_clamped = max(0.0, min(length, px))
        return c_per_m * (length + (eps_r - 1.0) * px_clamped)

    def _accel(px: float) -> float:
        if px < 0.0 or px > length:
            return 0.0
        cap = _cap(px)
        force = (0.5 * q * q * dc_dx) / (cap * cap)
        return force / m

    def _energy(px: float, pv: float) -> float:
        return 0.5 * m * pv * pv + (0.5 * q * q) / _cap(px)

    e0 = _energy(x, v)
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x_m": x, "v_mps": v, "total_energy_j": e0})

    acc = _accel(x)
    for step in range(1, n_steps + 1):
        x = x + v * dt + 0.5 * acc * dt * dt
        acc_new = _accel(x)
        v = v + 0.5 * (acc + acc_new) * dt
        acc = acc_new

        energy = _energy(x, v)
        if 0.0 <= x <= length:
            max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "v_mps": v,
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "v_mps": v,
        "initial_energy_j": e0,
        "total_energy_j": _energy(x, v),
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
