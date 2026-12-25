"""Discrete-time RK4 simulation for ultracentrifuge radial sedimentation trajectory."""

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


def simulate_ultracentrifuge_trajectory(
    duration_s: float = 3600.0,
    steps: int = 1000,
    *,
    sedimentation_coeff_s: float = 4.5e-13,
    omega_rad_s: float = 5000.0,
    r0_m: float = 0.05,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dr/dt = s * omega^2 * r via RK4 and compare with analytic exponential."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    s = validate_finite(sedimentation_coeff_s, "sedimentation_coeff_s", positive=True)
    omega = validate_finite(omega_rad_s, "omega_rad_s", positive=True)
    r = validate_finite(r0_m, "r0_m", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    rate = s * omega * omega
    dt = t_end / n_steps
    r_init = r
    max_err = 0.0

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float]:
        return (rate * state[0],)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "radius_m": r, "velocity_mps": rate * r})

    for step in range(1, n_steps + 1):
        r, = rk4_step(_deriv, (step - 1) * dt, (r,), dt)

        t_now = step * dt
        exact = r_init * math.exp(rate * t_now)
        max_err = max(max_err, abs(r - exact))
        if step in sample_idx:
            samples.append({"time_s": t_now, "radius_m": r, "velocity_mps": rate * r})

    return {
        "radius_m": r,
        "final_velocity_mps": rate * r,
        "max_analytic_error_m": max_err,
        "samples": numbered_observations(samples),
    }
