"""Discrete-time RK4 simulation for a Foucault pendulum on a rotating Earth."""

import math
from typing import Any

from .exam_science_common import EARTH_OMEGA_RAD_S, STANDARD_GRAVITY_MPS2
from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_foucault_pendulum(
    duration_s: float = 300.0,
    steps: int = 6000,
    *,
    length_m: float = 10.0,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
    latitude_deg: float = 35.0,
    omega_earth_rad_s: float = EARTH_OMEGA_RAD_S,
    x0_m: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 2D Foucault pendulum motion with Coriolis coupling via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    lat = validate_finite(latitude_deg, "latitude_deg")
    if lat <= -90.0 or lat >= 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be in (-90, 90) and non-zero")
    omega_e = validate_finite(omega_earth_rad_s, "omega_earth_rad_s", positive=True)
    x = validate_finite(x0_m, "x0_m")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    omega0_sq = g / length
    two_oz = 2.0 * omega_e * math.sin(math.radians(lat))
    y = 0.0
    vx = 0.0
    vy = 0.0
    dt = t_end / n_steps

    def _deriv(sx: float, sy: float, svx: float, svy: float) -> tuple[float, float, float, float]:
        ax = two_oz * svy - omega0_sq * sx
        ay = -two_oz * svx - omega0_sq * sy
        return svx, svy, ax, ay

    def _energy(sx: float, sy: float, svx: float, svy: float) -> float:
        return 0.5 * (svx * svx + svy * svy) + 0.5 * omega0_sq * (sx * sx + sy * sy)

    e0 = _energy(x, y, vx, vy)
    max_energy_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x_m": x, "y_m": y, "specific_energy_j_per_kg": e0})

    for step in range(1, n_steps + 1):
        x, y, vx, vy = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (x, y, vx, vy), dt)

        energy = _energy(x, y, vx, vy)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "specific_energy_j_per_kg": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "initial_energy_j_per_kg": e0,
        "max_energy_error_j_per_kg": max_energy_error,
        "samples": numbered_observations(samples),
    }
