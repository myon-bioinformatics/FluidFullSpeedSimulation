"""Discrete-time Velocity Verlet simulation for 2D Keplerian central-force orbit."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_kepler_orbit(
    duration_s: float = 6.0,
    steps: int = 3000,
    *,
    mu_m3_s2: float = 1.0,
    r0_m: float = 1.0,
    v_perp0_mps: float = 1.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 2D inverse-square orbital motion via symplectic Velocity Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    mu = validate_finite(mu_m3_s2, "mu_m3_s2", positive=True)
    x = validate_finite(r0_m, "r0_m", positive=True)
    y = 0.0
    vx = 0.0
    vy = validate_finite(v_perp0_mps, "v_perp0_mps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _accel(px: float, py: float) -> tuple[float, float, float]:
        r_sq = px * px + py * py
        r = math.sqrt(r_sq)
        if r == 0.0:
            raise ValueError("orbital radius collapsed to zero")
        inv_r3 = -mu / (r_sq * r)
        return inv_r3 * px, inv_r3 * py, r

    def _metrics(px: float, py: float, pvx: float, pvy: float) -> tuple[float, float, float]:
        r = math.hypot(px, py)
        eps = 0.5 * (pvx * pvx + pvy * pvy) - mu / r
        h = px * pvy - py * pvx
        return r, eps, h

    r_0, e0, h0 = _metrics(x, y, vx, vy)
    max_energy_error = 0.0
    max_ang_mom_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "y_m": y,
                "vx_mps": vx,
                "vy_mps": vy,
                "radius_m": r_0,
                "specific_energy_j_per_kg": e0,
                "specific_angular_momentum_m2_s": h0,
            }
        )

    ax, ay, _ = _accel(x, y)
    for step in range(1, n_steps + 1):
        x = x + vx * dt + 0.5 * ax * dt * dt
        y = y + vy * dt + 0.5 * ay * dt * dt
        ax_new, ay_new, _ = _accel(x, y)
        vx = vx + 0.5 * (ax + ax_new) * dt
        vy = vy + 0.5 * (ay + ay_new) * dt
        ax, ay = ax_new, ay_new

        r, eps, h = _metrics(x, y, vx, vy)
        max_energy_error = max(max_energy_error, abs(eps - e0))
        max_ang_mom_error = max(max_ang_mom_error, abs(h - h0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "radius_m": r,
                    "specific_energy_j_per_kg": eps,
                    "specific_angular_momentum_m2_s": h,
                }
            )

    r_f, e_f, h_f = _metrics(x, y, vx, vy)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "radius_m": r_f,
        "initial_energy_j_per_kg": e0,
        "specific_energy_j_per_kg": e_f,
        "max_energy_error_j_per_kg": max_energy_error,
        "initial_angular_momentum_m2_s": h0,
        "specific_angular_momentum_m2_s": h_f,
        "max_angular_momentum_error_m2_s": max_ang_mom_error,
        "samples": numbered_observations(samples),
    }
