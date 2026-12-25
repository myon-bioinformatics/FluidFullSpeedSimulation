"""Discrete-time RK4 simulation for Lotka-Volterra predator-prey dynamics."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_predator_prey(
    duration_s: float = 10.0,
    steps: int = 4000,
    *,
    alpha: float = 1.0,
    beta: float = 0.1,
    gamma: float = 1.5,
    delta: float = 0.075,
    prey0: float = 20.0,
    predator0: float = 5.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Lotka-Volterra predator-prey equations and invariant V via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a = validate_finite(alpha, "alpha", positive=True)
    b = validate_finite(beta, "beta", positive=True)
    g = validate_finite(gamma, "gamma", positive=True)
    d = validate_finite(delta, "delta", positive=True)
    x = validate_finite(prey0, "prey0", positive=True)
    y = validate_finite(predator0, "predator0", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(sx: float, sy: float) -> tuple[float, float]:
        return a * sx - b * sx * sy, d * sx * sy - g * sy

    def _invariant(sx: float, sy: float) -> float:
        if sx <= 0.0 or sy <= 0.0:
            raise ValueError("population became non-positive during integration")
        return d * sx - g * math.log(sx) + b * sy - a * math.log(sy)

    v0 = _invariant(x, y)
    max_invariant_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "prey": x, "predator": y, "invariant_v": v0})

    for step in range(1, n_steps + 1):
        x, y = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (x, y), dt)

        v_cur = _invariant(x, y)
        max_invariant_error = max(max_invariant_error, abs(v_cur - v0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "prey": x,
                    "predator": y,
                    "invariant_v": v_cur,
                }
            )

    v_f = _invariant(x, y)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "prey": x,
        "predator": y,
        "initial_invariant_v": v0,
        "invariant_v": v_f,
        "max_invariant_error": max_invariant_error,
        "samples": numbered_observations(samples),
    }
