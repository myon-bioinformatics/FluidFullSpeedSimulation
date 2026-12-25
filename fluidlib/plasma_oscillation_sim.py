"""Discrete Velocity-Verlet simulation for Langmuir electron plasma oscillations."""

import math
from typing import Any

from fluidlib import E_CHARGE
from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

EPSILON_0 = 8.8541878128e-12
M_ELECTRON = 9.1093837015e-31


def simulate_plasma_oscillation(
    duration_s: float = 1.0e-8,
    steps: int = 2000,
    *,
    electron_density_m3: float = 1.0e16,
    x0_m: float = 1.0e-4,
    v0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate collective electron plasma oscillation d2x/dt2 = -omega_p^2 x via Velocity-Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_e = validate_finite(electron_density_m3, "electron_density_m3", positive=True)
    x = validate_finite(x0_m, "x0_m")
    v = validate_finite(v0_mps, "v0_mps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    omega_p_sq = (n_e * E_CHARGE * E_CHARGE) / (EPSILON_0 * M_ELECTRON)
    omega_p = math.sqrt(omega_p_sq)
    dt = t_end / n_steps

    def _energy(pos: float, vel: float) -> float:
        return 0.5 * (vel * vel + omega_p_sq * pos * pos)

    e0 = _energy(x, v)
    max_err_ratio = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "displacement_m": x, "velocity_mps": v})

    acc = -omega_p_sq * x
    for step in range(1, n_steps + 1):
        v_half = v + 0.5 * dt * acc
        x = x + dt * v_half
        acc_next = -omega_p_sq * x
        v = v_half + 0.5 * dt * acc_next
        acc = acc_next

        e_now = _energy(x, v)
        if e0 > 0.0:
            max_err_ratio = max(max_err_ratio, abs(e_now - e0) / e0)
        if step in sample_idx:
            samples.append({"time_s": step * dt, "displacement_m": x, "velocity_mps": v})

    return {
        "plasma_omega_rad_s": omega_p,
        "displacement_m": x,
        "velocity_mps": v,
        "max_energy_error_ratio": max_err_ratio,
        "samples": numbered_observations(samples),
    }
