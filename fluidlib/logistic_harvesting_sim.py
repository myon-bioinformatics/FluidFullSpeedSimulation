"""Discrete-time RK4 simulation for logistic population harvesting and yield."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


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
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    pop = validate_finite(n0, "n0", positive=True)
    rate = validate_finite(r, "r", positive=True)
    cap = validate_finite(carrying_capacity, "carrying_capacity", positive=True)
    h = validate_finite(harvest_rate, "harvest_rate", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    cum_yield = 0.0

    def _deriv(npop: float) -> tuple[float, float]:
        dn = rate * npop * (1.0 - npop / cap) - h * npop
        dy = h * npop
        return dn, dy

    sample_idx = sample_indices(n_steps, n_samples)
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
        "samples": numbered_observations(samples),
    }
