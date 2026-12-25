"""Discrete-time RK4 simulation for glacial isostatic rebound relaxation."""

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


def simulate_isostatic_rebound(
    duration_s: float = 3.0e11,
    steps: int = 1000,
    *,
    ice_thickness_m: float = 2000.0,
    ice_density_kg_m3: float = 917.0,
    mantle_density_kg_m3: float = 3300.0,
    relaxation_tau_s: float = 1.2e11,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate viscoelastic mantle rebound dw/dt = -w / tau via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    h_ice = validate_finite(ice_thickness_m, "ice_thickness_m", nonnegative=True)
    rho_i = validate_finite(ice_density_kg_m3, "ice_density_kg_m3", positive=True)
    rho_m = validate_finite(mantle_density_kg_m3, "mantle_density_kg_m3", positive=True)
    tau = validate_finite(relaxation_tau_s, "relaxation_tau_s", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    w0 = (rho_i / rho_m) * h_ice
    w = w0
    dt = t_end / n_steps
    max_err = 0.0

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float]:
        return (-state[0] / tau,)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "depression_m": w, "uplift_m": 0.0})

    for step in range(1, n_steps + 1):
        w, = rk4_step(_deriv, (step - 1) * dt, (w,), dt)

        t_now = step * dt
        exact = w0 * math.exp(-t_now / tau)
        max_err = max(max_err, abs(w - exact))
        if step in sample_idx:
            samples.append({"time_s": t_now, "depression_m": w, "uplift_m": w0 - w})

    return {
        "initial_depression_m": w0,
        "depression_m": w,
        "uplift_m": w0 - w,
        "max_analytic_error_m": max_err,
        "samples": numbered_observations(samples),
    }
