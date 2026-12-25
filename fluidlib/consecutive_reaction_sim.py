"""Discrete-time RK4 simulation for consecutive first-order reactions A -> B -> C."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_consecutive_reaction(
    duration_s: float = 3.0,
    steps: int = 1000,
    *,
    a0: float = 1.0,
    k1: float = 0.8,
    k2: float = 0.3,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate A -> B -> C consecutive first-order kinetics via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    init_a = validate_finite(a0, "a0", positive=True)
    rate1 = validate_finite(k1, "k1", positive=True)
    rate2 = validate_finite(k2, "k2", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    a_conc = init_a
    b_conc = 0.0
    c_conc = 0.0
    max_mass_error = 0.0

    def _deriv(sa: float, sb: float) -> tuple[float, float, float]:
        da = -rate1 * sa
        db = rate1 * sa - rate2 * sb
        dc = rate2 * sb
        return da, db, dc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "a": a_conc, "b": b_conc, "c": c_conc})

    for step in range(1, n_steps + 1):
        a_conc, b_conc, c_conc = rk4_step(
            lambda _t, s: _deriv(s[0], s[1]), (step - 1) * dt, (a_conc, b_conc, c_conc), dt,
        )

        max_mass_error = max(max_mass_error, abs((a_conc + b_conc + c_conc) - init_a))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "a": a_conc,
                    "b": b_conc,
                    "c": c_conc,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "a": a_conc,
        "b": b_conc,
        "c": c_conc,
        "initial_a": init_a,
        "max_mass_error": max_mass_error,
        "samples": numbered_observations(samples),
    }
