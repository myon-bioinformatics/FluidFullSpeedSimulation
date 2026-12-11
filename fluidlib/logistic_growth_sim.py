"""Discrete-time RK4 simulation for logistic population growth."""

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


def simulate_logistic_growth(
    duration_s: float = 6.0,
    steps: int = 1000,
    *,
    n0: float = 10.0,
    r: float = 0.6,
    carrying_capacity: float = 100.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate logistic population growth dN/dt = r * N * (1 - N / K) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    pop = _validate_finite(n0, "n0", positive=True)
    rate = _validate_finite(r, "r", positive=True)
    cap = _validate_finite(carrying_capacity, "carrying_capacity", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _dndt(n_val: float) -> float:
        return rate * n_val * (1.0 - n_val / cap)

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "population": pop, "growth_rate": _dndt(pop)})

    for step in range(1, n_steps + 1):
        k1 = _dndt(pop)
        k2 = _dndt(pop + 0.5 * dt * k1)
        k3 = _dndt(pop + 0.5 * dt * k2)
        k4 = _dndt(pop + dt * k3)
        pop += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "population": pop,
                    "growth_rate": _dndt(pop),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "population": pop,
        "growth_rate": _dndt(pop),
        "carrying_capacity": cap,
        "samples": samples,
    }
