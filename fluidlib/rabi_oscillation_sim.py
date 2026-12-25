"""Discrete-time RK4 simulation for two-level quantum Rabi Bloch-vector dynamics."""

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


def simulate_rabi_bloch_vector(
    duration_s: float = 6.0,
    steps: int = 2000,
    *,
    rabi_omega_rad_s: float = 2.0,
    detuning_rad_s: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate optical Bloch equations (u, v, w) for a driven two-level system via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    omega0 = validate_finite(rabi_omega_rad_s, "rabi_omega_rad_s", positive=True)
    delta = validate_finite(detuning_rad_s, "detuning_rad_s")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    u = 0.0
    v = 0.0
    w = -1.0
    dt = t_end / n_steps
    max_norm_error = 0.0

    def _deriv(su: float, sv: float, sw: float) -> tuple[float, float, float]:
        return -delta * sv, delta * su - omega0 * sw, omega0 * sv

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "u": u, "v": v, "w": w, "p_excited": 0.5 * (1.0 + w)})

    for step in range(1, n_steps + 1):
        u, v, w = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (u, v, w), dt)

        norm = math.sqrt(u * u + v * v + w * w)
        max_norm_error = max(max_norm_error, abs(norm - 1.0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "u": u,
                    "v": v,
                    "w": w,
                    "p_excited": 0.5 * (1.0 + w),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "u": u,
        "v": v,
        "w": w,
        "p_excited": 0.5 * (1.0 + w),
        "max_norm_error": max_norm_error,
        "samples": numbered_observations(samples),
    }
