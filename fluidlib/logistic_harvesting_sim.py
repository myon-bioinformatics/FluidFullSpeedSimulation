"""Discrete-time RK4 simulation for logistic population harvesting and yield."""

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


def simulate_logistic_harvesting(
    duration_s: float = 20.0,
    steps: int = 2000,
    *,
    n0: float = 500.0,
    r: float = 0.8,
    carrying_capacity: float = 1000.0,
    harvest_rate: float = 0.3,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate harvested logistic population dN/dt = r*N*(1 - N/K) - h*N via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    pop = _validate_finite(n0, "n0", positive=True)
    rate = _validate_finite(r, "r", positive=True)
    cap = _validate_finite(carrying_capacity, "carrying_capacity", positive=True)
    h = _validate_finite(harvest_rate, "harvest_rate", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    cum_yield = 0.0

    def _deriv(npop: float) -> tuple[float, float]:
        dn = rate * npop * (1.0 - npop / cap) - h * npop
        dy = h * npop
        return dn, dy

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "population": pop, "cumulative_yield": cum_yield})

    for step in range(1, n_steps + 1):
        k1 = _deriv(pop)
        k2 = _deriv(pop + 0.5 * dt * k1[0])
        k3 = _deriv(pop + 0.5 * dt * k2[0])
        k4 = _deriv(pop + dt * k3[0])

        pop += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        cum_yield += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "population": pop,
                    "cumulative_yield": cum_yield,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "population": pop,
        "cumulative_yield": cum_yield,
        "yield_rate": h * pop,
        "samples": samples,
    }
