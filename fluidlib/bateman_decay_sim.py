"""Discrete-time RK4 simulation for Bateman two-step radioactive decay (A -> B -> C)."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_bateman_decay(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    lambda_a: float = 0.5,
    lambda_b: float = 0.2,
    n_a0: float = 1000.0,
    n_b0: float = 0.0,
    n_c0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-step radioactive decay chain via RK4 with total-atom conservation."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    la = validate_finite(lambda_a, "lambda_a", positive=True)
    lb = validate_finite(lambda_b, "lambda_b", positive=True)
    n_a = validate_finite(n_a0, "n_a0", nonnegative=True)
    n_b = validate_finite(n_b0, "n_b0", nonnegative=True)
    n_c = validate_finite(n_c0, "n_c0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    total0 = validate_finite(n_a + n_b + n_c, "total atoms", nonnegative=True)
    if t_end > 0.0:
        validate_finite(dt, "time step", positive=True)
        if max(la, lb) * dt > 1.0:
            raise ValueError("RK4 exceeds the physical-stage limit; increase steps")
    max_n_b = n_b
    t_peak_b = 0.0
    max_err = 0.0

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float, float, float]:
        a, b, _ = (validate_finite(v, "RK4 atom count", nonnegative=True) for v in state)
        da = -la * a
        dc = lb * b
        return da, -da - dc, dc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "n_a": n_a, "n_b": n_b, "n_c": n_c})

    for step in range(1, n_steps + 1):
        n_a, n_b, n_c = rk4_step(_deriv, (step - 1) * dt, (n_a, n_b, n_c), dt)
        for value in (n_a, n_b, n_c):
            validate_finite(value, "RK4 atom count", nonnegative=True)

        t_now = step * dt
        if n_b > max_n_b:
            max_n_b = n_b
            t_peak_b = t_now
        max_err = max(max_err, abs((n_a + n_b + n_c) - total0))

        if step in sample_idx:
            samples.append({"time_s": t_now, "n_a": n_a, "n_b": n_b, "n_c": n_c})

    return {
        "n_a": n_a,
        "n_b": n_b,
        "n_c": n_c,
        "max_n_b": max_n_b,
        "t_peak_b_s": t_peak_b,
        "max_conservation_error": max_err,
        "samples": numbered_observations(samples),
    }
