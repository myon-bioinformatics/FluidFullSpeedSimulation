"""Discrete-time RK4 simulation for geostrophic adjustment and inertial oscillation."""

import math
from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

EARTH_OMEGA_RAD_S = 7.2921159e-5


def simulate_geostrophic_adjustment(
    duration_s: float = 86400.0,
    steps: int = 2000,
    *,
    latitude_deg: float = 35.0,
    geostrophic_u_mps: float = 10.0,
    u0_mps: float = 0.0,
    v0_mps: float = 0.0,
    omega_rad_s: float = EARTH_OMEGA_RAD_S,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Coriolis adjustment du/dt = f*v, dv/dt = -f*(u - ug) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    lat = validate_finite(latitude_deg, "latitude_deg")
    if abs(lat) > 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be non-zero in [-90, 90]")
    ug = validate_finite(geostrophic_u_mps, "geostrophic_u_mps")
    u = validate_finite(u0_mps, "u0_mps")
    v = validate_finite(v0_mps, "v0_mps")
    omega = validate_finite(omega_rad_s, "omega_rad_s", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    f = 2.0 * omega * math.sin(math.radians(lat))
    dt = t_end / n_steps
    inv0 = (u - ug) ** 2 + v * v
    max_inv_err = 0.0

    def _deriv(cu: float, cv: float) -> tuple[float, float]:
        return f * cv, -f * (cu - ug)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "u_mps": u, "v_mps": v})

    for step in range(1, n_steps + 1):
        k1 = _deriv(u, v)
        k2 = _deriv(u + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1])
        k3 = _deriv(u + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1])
        k4 = _deriv(u + dt * k3[0], v + dt * k3[1])

        u += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        inv_now = (u - ug) ** 2 + v * v
        max_inv_err = max(max_inv_err, abs(inv_now - inv0))

        if step in sample_idx:
            samples.append({"time_s": step * dt, "u_mps": u, "v_mps": v})

    return {
        "coriolis_f_rad_s": f,
        "u_mps": u,
        "v_mps": v,
        "max_invariant_error": max_inv_err,
        "samples": samples,
    }
