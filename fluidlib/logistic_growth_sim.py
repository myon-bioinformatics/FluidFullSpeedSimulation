"""Discrete-time RK4 simulation for logistic population growth."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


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
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    pop = validate_finite(n0, "n0", positive=True)
    rate = validate_finite(r, "r", positive=True)
    cap = validate_finite(carrying_capacity, "carrying_capacity", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _dndt(n_val: float) -> float:
        return rate * n_val * (1.0 - n_val / cap)

    sample_idx = sample_indices(n_steps, n_samples)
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
        "samples": numbered_observations(samples),
    }
