"""Discrete-time RK4 simulation for Langmuir adsorption-desorption surface kinetics."""

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_langmuir_adsorption(
    duration_s: float = 5.0,
    steps: int = 1000,
    *,
    pressure_pa: float = 100.0,
    k_ads_per_pa_s: float = 0.02,
    k_des_per_s: float = 0.5,
    theta0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dtheta/dt = k_a * P * (1 - theta) - k_d * theta via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    p = validate_finite(pressure_pa, "pressure_pa", nonnegative=True)
    ka = validate_finite(k_ads_per_pa_s, "k_ads_per_pa_s", positive=True)
    kd = validate_finite(k_des_per_s, "k_des_per_s", positive=True)
    th = validate_finite(theta0, "theta0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if th > 1.0:
        raise ValueError("theta0 must be <= 1.0")

    dt = t_end / n_steps
    rate = ka * p + kd
    theta_eq = (ka * p) / rate
    th_init = th
    max_analytic_err = 0.0

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float]:
        val, = state
        return (ka * p * (1.0 - val) - kd * val,)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "theta": th, "empty_fraction": 1.0 - th})

    for step in range(1, n_steps + 1):
        th, = rk4_step(_deriv, (step - 1) * dt, (th,), dt)

        t_now = step * dt
        exact = theta_eq + (th_init - theta_eq) * math.exp(-rate * t_now)
        max_analytic_err = max(max_analytic_err, abs(th - exact))
        if step in sample_idx:
            samples.append({"time_s": t_now, "theta": th, "empty_fraction": 1.0 - th})

    return {
        "theta": th,
        "theta_eq": theta_eq,
        "max_analytic_error": max_analytic_err,
        "samples": numbered_observations(samples),
    }
