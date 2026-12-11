"""Discrete-time RK4 simulation for nonlinear Stefan-Boltzmann radiative cooling."""

import math
from typing import Any

STEFAN_BOLTZMANN = 5.670374419e-8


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


def simulate_radiative_cooling(
    duration_s: float = 1000.0,
    steps: int = 2000,
    *,
    heat_capacity_j_per_k: float = 500.0,
    emissivity: float = 0.9,
    area_m2: float = 0.1,
    t0_k: float = 600.0,
    t_env_k: float = 300.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate C * dT/dt = -eps * sigma * A * (T^4 - T_env^4) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    c_th = _validate_finite(heat_capacity_j_per_k, "heat_capacity_j_per_k", positive=True)
    eps = _validate_finite(emissivity, "emissivity", positive=True)
    if eps > 1.0:
        raise ValueError("emissivity must be <= 1")
    area = _validate_finite(area_m2, "area_m2", positive=True)
    temp = _validate_finite(t0_k, "t0_k", positive=True)
    t_env = _validate_finite(t_env_k, "t_env_k", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    coeff = eps * STEFAN_BOLTZMANN * area
    t_env4 = t_env**4
    q_rad = 0.0
    e0 = c_th * temp
    max_energy_error = 0.0

    def _deriv(t_val: float) -> tuple[float, float]:
        power = coeff * (t_val**4 - t_env4)
        return -power / c_th, power

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "temperature_k": temp,
                "radiated_energy_j": q_rad,
                "energy_balance_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(temp)
        k2 = _deriv(temp + 0.5 * dt * k1[0])
        k3 = _deriv(temp + 0.5 * dt * k2[0])
        k4 = _deriv(temp + dt * k3[0])

        temp += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        q_rad += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        bal = c_th * temp + q_rad
        max_energy_error = max(max_energy_error, abs(bal - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "temperature_k": temp,
                    "radiated_energy_j": q_rad,
                    "energy_balance_j": bal,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "temperature_k": temp,
        "radiated_energy_j": q_rad,
        "initial_energy_j": e0,
        "energy_balance_j": c_th * temp + q_rad,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
