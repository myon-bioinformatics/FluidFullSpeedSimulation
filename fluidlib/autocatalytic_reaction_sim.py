"""Discrete-time RK4 simulation for autocatalytic reaction A + B -> 2B."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_autocatalytic_reaction(
    duration_s: float = 8.0,
    steps: int = 1000,
    *,
    a0: float = 1.0,
    b0: float = 0.05,
    k: float = 0.8,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate A + B -> 2B autocatalytic kinetics via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a_conc = validate_finite(a0, "a0", positive=True)
    b_conc = validate_finite(b0, "b0", positive=True)
    rate_k = validate_finite(k, "k", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    total = a_conc + b_conc
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _deriv(sa: float, sb: float) -> tuple[float, float]:
        r = rate_k * sa * sb
        return -r, r

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "a": a_conc,
                "b": b_conc,
                "rate": rate_k * a_conc * b_conc,
            }
        )

    for step in range(1, n_steps + 1):
        a_conc, b_conc = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (a_conc, b_conc), dt)

        max_mass_error = max(max_mass_error, abs((a_conc + b_conc) - total))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "a": a_conc,
                    "b": b_conc,
                    "rate": rate_k * a_conc * b_conc,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "a": a_conc,
        "b": b_conc,
        "initial_total": total,
        "max_mass_error": max_mass_error,
        "samples": numbered_observations(samples),
    }
