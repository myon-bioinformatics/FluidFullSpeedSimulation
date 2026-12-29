"""Discrete Velocity-Verlet simulation for large-amplitude nonlinear pendulum."""

import math
from typing import Any

from fluidlib.exam_science_common import STANDARD_GRAVITY_MPS2
from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_nonlinear_pendulum(
    duration_s: float = 10.0,
    steps: int = 2000,
    *,
    length_m: float = 1.0,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
    theta0_rad: float = 1.2,
    omega0_rad_s: float = 0.0,
    mass_kg: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate nonlinear pendulum d2theta/dt2 = -(g/L) sin(theta) via Velocity-Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(gravity_mps2, "gravity_mps2", positive=True)
    theta = validate_finite(theta0_rad, "theta0_rad")
    omega = validate_finite(omega0_rad_s, "omega0_rad_s")
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if abs(theta) >= math.pi:
        raise ValueError("abs(theta0_rad) must be < pi")

    dt = t_end / n_steps
    g_over_l = g / length

    def _energy(th: float, om: float) -> float:
        ke = 0.5 * mass * (length * om) ** 2
        pe = mass * g * length * (1.0 - math.cos(th))
        return ke + pe

    e0 = _energy(theta, omega)
    max_err = 0.0
    crossings: list[float] = []

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "theta_rad": theta, "omega_rad_s": omega, "energy_j": e0})

    acc = -g_over_l * math.sin(theta)
    for step in range(1, n_steps + 1):
        prev_theta = theta
        omega_half = omega + 0.5 * dt * acc
        theta = theta + dt * omega_half
        acc_next = -g_over_l * math.sin(theta)
        omega = omega_half + 0.5 * dt * acc_next
        acc = acc_next

        t_now = step * dt
        if prev_theta > 0.0 and theta <= 0.0:
            frac = prev_theta / (prev_theta - theta)
            crossings.append((step - 1 + frac) * dt)

        e_now = _energy(theta, omega)
        max_err = max(max_err, abs(e_now - e0))
        if step in sample_idx:
            samples.append({"time_s": t_now, "theta_rad": theta, "omega_rad_s": omega, "energy_j": e_now})

    measured_period = crossings[1] - crossings[0] if len(crossings) >= 2 else 0.0

    return {
        "theta_rad": theta,
        "omega_rad_s": omega,
        "initial_energy_j": e0,
        "max_energy_error_j": max_err,
        "measured_period_s": measured_period,
        "samples": numbered_observations(samples),
    }
