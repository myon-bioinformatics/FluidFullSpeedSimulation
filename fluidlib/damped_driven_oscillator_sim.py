"""Discrete-time RK4 simulation for a damped driven harmonic oscillator."""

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


def simulate_damped_driven_oscillator(
    duration_s: float = 6.0,
    steps: int = 3000,
    *,
    mass_kg: float = 1.0,
    damping_newtons_times_seconds_per_meter: float = 0.4,
    stiffness_newtons_per_meter: float = 16.0,
    drive_force_n: float = 2.0,
    drive_omega_rad_s: float = 4.0,
    x0_m: float = 0.0,
    v0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate m * x'' + c * x' + k * x = F0 * cos(w_d * t) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    c = validate_finite(damping_newtons_times_seconds_per_meter, "damping_newtons_times_seconds_per_meter", nonnegative=True)
    k = validate_finite(stiffness_newtons_per_meter, "stiffness_newtons_per_meter", positive=True)
    f0 = validate_finite(drive_force_n, "drive_force_n", nonnegative=True)
    wd = validate_finite(drive_omega_rad_s, "drive_omega_rad_s", positive=True)
    x = validate_finite(x0_m, "x0_m")
    v = validate_finite(v0_mps, "v0_mps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    w_damp = 0.0
    w_drive = 0.0
    e0 = 0.5 * m * v * v + 0.5 * k * x * x
    max_energy_error = 0.0

    def _deriv(time: float, sx: float, sv: float) -> tuple[float, float, float, float]:
        f_ext = f0 * math.cos(wd * time)
        ax = (f_ext - c * sv - k * sx) / m
        return sv, ax, c * sv * sv, f_ext * sv

    def _metrics(sx: float, sv: float, wdamp: float, wdrv: float) -> tuple[float, float, float]:
        ke = 0.5 * m * sv * sv
        pe = 0.5 * k * sx * sx
        bal = ke + pe + wdamp - wdrv
        return ke, pe, bal

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        ke0, pe0, bal0 = _metrics(x, v, w_damp, w_drive)
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "v_mps": v,
                "kinetic_energy_j": ke0,
                "potential_energy_j": pe0,
                "damped_energy_j": w_damp,
                "drive_work_j": w_drive,
                "energy_balance_j": bal0,
            }
        )

    for step in range(1, n_steps + 1):
        x, v, w_damp, w_drive = rk4_step(
            lambda t, s: _deriv(t, s[0], s[1]), (step - 1) * dt, (x, v, w_damp, w_drive), dt,
        )

        ke, pe, bal = _metrics(x, v, w_damp, w_drive)
        max_energy_error = max(max_energy_error, abs(bal - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "v_mps": v,
                    "kinetic_energy_j": ke,
                    "potential_energy_j": pe,
                    "damped_energy_j": w_damp,
                    "drive_work_j": w_drive,
                    "energy_balance_j": bal,
                }
            )

    ke_f, pe_f, bal_f = _metrics(x, v, w_damp, w_drive)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "v_mps": v,
        "kinetic_energy_j": ke_f,
        "potential_energy_j": pe_f,
        "damped_energy_j": w_damp,
        "drive_work_j": w_drive,
        "initial_energy_j": e0,
        "energy_balance_j": bal_f,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
