"""Discrete-time RK4 simulation for Stokes viscous settling of a sphere."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_stokes_settling(
    duration_s: float = 0.1,
    steps: int = 1000,
    *,
    radius_m: float = 1.0e-3,
    rho_particle_kg_m3: float = 2500.0,
    rho_fluid_kg_m3: float = 1000.0,
    viscosity_pa_s: float = 0.05,
    g_mps2: float = 9.8,
    v0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate sphere settling under gravity, buoyancy, and Stokes drag via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a = validate_finite(radius_m, "radius_m", positive=True)
    rho_p = validate_finite(rho_particle_kg_m3, "rho_particle_kg_m3", positive=True)
    rho_f = validate_finite(rho_fluid_kg_m3, "rho_fluid_kg_m3", positive=True)
    eta = validate_finite(viscosity_pa_s, "viscosity_pa_s", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    v = validate_finite(v0_mps, "v0_mps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    vol = (4.0 / 3.0) * math.pi * (a**3)
    m_p = vol * rho_p
    f_net_grav = vol * (rho_p - rho_f) * g
    b_stokes = 6.0 * math.pi * eta * a
    dt = t_end / n_steps

    z = 0.0
    w_drag = 0.0
    k0 = 0.5 * m_p * v * v
    max_energy_error = 0.0

    def _deriv(sv: float) -> tuple[float, float, float]:
        acc = (f_net_grav - b_stokes * sv) / m_p
        return sv, acc, b_stokes * sv * sv

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "distance_m": z, "velocity_mps": v, "drag_work_j": w_drag})

    for step in range(1, n_steps + 1):
        k1 = _deriv(v)
        k2 = _deriv(v + 0.5 * dt * k1[1])
        k3 = _deriv(v + 0.5 * dt * k2[1])
        k4 = _deriv(v + dt * k3[1])

        z += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w_drag += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        ke = 0.5 * m_p * v * v
        bal = ke + w_drag - f_net_grav * z
        max_energy_error = max(max_energy_error, abs(bal - k0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "distance_m": z,
                    "velocity_mps": v,
                    "drag_work_j": w_drag,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "distance_m": z,
        "velocity_mps": v,
        "drag_work_j": w_drag,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
