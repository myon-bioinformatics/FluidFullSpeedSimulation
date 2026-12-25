"""Discrete-time RK4 simulation for horizontal Coriolis inertial oscillations."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_coriolis_inertial(
    duration_s: float = 86400.0,
    steps: int = 2000,
    *,
    omega_earth_rad_s: float = 7.292115e-5,
    latitude_deg: float = 35.0,
    vx0_mps: float = 10.0,
    vy0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate horizontal Coriolis inertial motion via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    omega = validate_finite(omega_earth_rad_s, "omega_earth_rad_s", positive=True)
    lat = validate_finite(latitude_deg, "latitude_deg")
    if lat <= -90.0 or lat >= 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be in (-90, 90) and non-zero")
    vx = validate_finite(vx0_mps, "vx0_mps")
    vy = validate_finite(vy0_mps, "vy0_mps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    f = 2.0 * omega * math.sin(math.radians(lat))
    dt = t_end / n_steps
    x = 0.0
    y = 0.0
    s0 = math.hypot(vx, vy)
    max_speed_error = 0.0

    def _deriv(svx: float, svy: float) -> tuple[float, float, float, float]:
        return svx, svy, f * svy, -f * svx

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x_m": x, "y_m": y, "vx_mps": vx, "vy_mps": vy, "speed_mps": s0})

    for step in range(1, n_steps + 1):
        k1 = _deriv(vx, vy)
        k2 = _deriv(vx + 0.5 * dt * k1[2], vy + 0.5 * dt * k1[3])
        k3 = _deriv(vx + 0.5 * dt * k2[2], vy + 0.5 * dt * k2[3])
        k4 = _deriv(vx + dt * k3[2], vy + dt * k3[3])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        vx += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        vy += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        spd = math.hypot(vx, vy)
        max_speed_error = max(max_speed_error, abs(spd - s0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "speed_mps": spd,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "initial_speed_mps": s0,
        "speed_mps": math.hypot(vx, vy),
        "max_speed_error_mps": max_speed_error,
        "samples": numbered_observations(samples),
    }
