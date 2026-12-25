"""Discrete-time RK4 simulation for second-order bimolecular reaction A + B -> C."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_second_order_reaction(
    duration_s: float = 5.0,
    steps: int = 1000,
    *,
    a0: float = 1.0,
    b0: float = 1.5,
    k: float = 0.4,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate A + B -> C second-order kinetics via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    init_a = validate_finite(a0, "a0", positive=True)
    init_b = validate_finite(b0, "b0", positive=True)
    rate_k = validate_finite(k, "k", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    a_conc = init_a
    b_conc = init_b
    c_conc = 0.0
    max_stoich_error = 0.0

    def _deriv(sa: float, sb: float) -> tuple[float, float, float]:
        r = rate_k * sa * sb
        return -r, -r, r

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "a": a_conc, "b": b_conc, "c": c_conc})

    for step in range(1, n_steps + 1):
        d1 = _deriv(a_conc, b_conc)
        d2 = _deriv(a_conc + 0.5 * dt * d1[0], b_conc + 0.5 * dt * d1[1])
        d3 = _deriv(a_conc + 0.5 * dt * d2[0], b_conc + 0.5 * dt * d2[1])
        d4 = _deriv(a_conc + dt * d3[0], b_conc + dt * d3[1])

        a_conc += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        b_conc += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        c_conc += (dt / 6.0) * (d1[2] + 2.0 * d2[2] + 2.0 * d3[2] + d4[2])

        err_a = abs((a_conc + c_conc) - init_a)
        err_b = abs((b_conc + c_conc) - init_b)
        max_stoich_error = max(max_stoich_error, err_a, err_b)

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
        "max_stoichiometric_error": max_stoich_error,
        "samples": numbered_observations(samples),
    }
