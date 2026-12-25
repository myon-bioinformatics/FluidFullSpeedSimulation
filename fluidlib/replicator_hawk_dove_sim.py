"""Discrete-time RK4 simulation for Hawk-Dove replicator dynamics."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_hawk_dove_replicator(
    duration_s: float = 20.0,
    steps: int = 1000,
    *,
    resource_value_v: float = 4.0,
    fighting_cost_c: float = 6.0,
    p0: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dp/dt = p(1-p)(W_H(p) - W_D(p)) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    v = validate_finite(resource_value_v, "resource_value_v", positive=True)
    c = validate_finite(fighting_cost_c, "fighting_cost_c", positive=True)
    p = validate_finite(p0, "p0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if p > 1.0:
        raise ValueError("p0 must be <= 1.0")

    dt = t_end / n_steps
    min_p = p
    max_p = p

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float]:
        freq, = state
        w_h = freq * 0.5 * (v - c) + (1.0 - freq) * v
        w_d = (1.0 - freq) * 0.5 * v
        return (freq * (1.0 - freq) * (w_h - w_d),)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "hawk_freq": p, "dove_freq": 1.0 - p})

    for step in range(1, n_steps + 1):
        p, = rk4_step(_deriv, (step - 1) * dt, (p,), dt)
        min_p = min(min_p, p)
        max_p = max(max_p, p)

        if step in sample_idx:
            samples.append({"time_s": step * dt, "hawk_freq": p, "dove_freq": 1.0 - p})

    return {
        "hawk_freq": p,
        "dove_freq": 1.0 - p,
        "min_hawk_freq": min_p,
        "max_hawk_freq": max_p,
        "samples": numbered_observations(samples),
    }
