"""Discrete-time RK4 simulation for the SIR epidemic compartmental model."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_sir_epidemic(
    duration_s: float = 60.0,
    steps: int = 2400,
    *,
    population: float = 1000.0,
    beta: float = 0.4,
    gamma: float = 0.1,
    s0: float = 990.0,
    i0: float = 10.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate SIR epidemic dynamics and verify population & first-integral invariants."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_pop = validate_finite(population, "population", positive=True)
    b_rate = validate_finite(beta, "beta", positive=True)
    g_rate = validate_finite(gamma, "gamma", positive=True)
    s = validate_finite(s0, "s0", positive=True)
    i = validate_finite(i0, "i0", positive=True)
    if s + i > n_pop + 1e-9:
        raise ValueError("s0 + i0 must not exceed population")
    r = n_pop - s - i
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    s_thresh = n_pop * g_rate / b_rate

    def _deriv(ss: float, si: float) -> tuple[float, float, float]:
        inf_rate = b_rate * ss * si / n_pop
        rec_rate = g_rate * si
        return -inf_rate, inf_rate - rec_rate, rec_rate

    def _invariant(ss: float, si: float) -> float:
        return si + ss - s_thresh * math.log(ss)

    c0 = _invariant(s, i)
    max_pop_error = 0.0
    max_inv_error = 0.0
    peak_infected = i

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "susceptible": s,
                "infected": i,
                "recovered": r,
                "invariant_c": c0,
            }
        )

    for step in range(1, n_steps + 1):
        d1 = _deriv(s, i)
        d2 = _deriv(s + 0.5 * dt * d1[0], i + 0.5 * dt * d1[1])
        d3 = _deriv(s + 0.5 * dt * d2[0], i + 0.5 * dt * d2[1])
        d4 = _deriv(s + dt * d3[0], i + dt * d3[1])

        s += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        i += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        r += (dt / 6.0) * (d1[2] + 2.0 * d2[2] + 2.0 * d3[2] + d4[2])

        peak_infected = max(peak_infected, i)
        max_pop_error = max(max_pop_error, abs((s + i + r) - n_pop))
        inv = _invariant(s, i)
        max_inv_error = max(max_inv_error, abs(inv - c0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "susceptible": s,
                    "infected": i,
                    "recovered": r,
                    "invariant_c": inv,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "susceptible": s,
        "infected": i,
        "recovered": r,
        "peak_infected": peak_infected,
        "max_population_error": max_pop_error,
        "max_invariant_error": max_inv_error,
        "samples": numbered_observations(samples),
    }
