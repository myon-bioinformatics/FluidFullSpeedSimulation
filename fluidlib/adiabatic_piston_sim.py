"""Discrete-time Velocity Verlet simulation for nonlinear adiabatic movable piston."""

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


def simulate_adiabatic_piston(
    duration_s: float = 0.5,
    steps: int = 2000,
    *,
    mass_kg: float = 2.0,
    area_m2: float = 0.01,
    p_eq_pa: float = 1.0e5,
    x0_m: float = 0.25,
    gamma: float = 1.4,
    x_init_m: float = 0.26,
    v_init_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate nonlinear adiabatic piston motion via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    area = _validate_finite(area_m2, "area_m2", positive=True)
    p_eq = _validate_finite(p_eq_pa, "p_eq_pa", positive=True)
    x0 = _validate_finite(x0_m, "x0_m", positive=True)
    gam = _validate_finite(gamma, "gamma", positive=True)
    if gam <= 1.0:
        raise ValueError("gamma must be > 1")
    x = _validate_finite(x_init_m, "x_init_m", positive=True)
    v = _validate_finite(v_init_mps, "v_init_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _potential(pos: float) -> float:
        if pos <= 0.0:
            raise ValueError("piston position became non-positive during integration")
        u = p_eq * area * pos + (p_eq * area * (x0**gam)) / ((gam - 1.0) * (pos ** (gam - 1.0)))
        u0 = p_eq * area * x0 + (p_eq * area * x0) / (gam - 1.0)
        return u - u0

    def _accel(pos: float) -> float:
        if pos <= 0.0:
            raise ValueError("piston position became non-positive during integration")
        p_gas = p_eq * ((x0 / pos) ** gam)
        return (p_gas - p_eq) * area / m

    e0 = 0.5 * m * v * v + _potential(x)
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "v_mps": v,
                "pressure_pa": p_eq * ((x0 / x) ** gam),
                "total_energy_j": e0,
            }
        )

    a = _accel(x)
    for step in range(1, n_steps + 1):
        x = x + v * dt + 0.5 * a * dt * dt
        a_new = _accel(x)
        v = v + 0.5 * (a + a_new) * dt
        a = a_new

        energy = 0.5 * m * v * v + _potential(x)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "v_mps": v,
                    "pressure_pa": p_eq * ((x0 / x) ** gam),
                    "total_energy_j": energy,
                }
            )

    e_final = 0.5 * m * v * v + _potential(x)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "v_mps": v,
        "pressure_pa": p_eq * ((x0 / x) ** gam),
        "initial_energy_j": e0,
        "total_energy_j": e_final,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
