"""Discrete-time RK4 simulation for a 1-layer greenhouse planetary energy balance."""

from typing import Any


from .exam_science_common import STEFAN_BOLTZMANN
from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_planetary_energy_balance(
    duration_s: float = 5.0e8,
    steps: int = 2000,
    *,
    heat_capacity_j_per_m2_k: float = 2.0e8,
    solar_constant_w_m2: float = 1361.0,
    albedo: float = 0.3,
    greenhouse_emissivity: float = 0.78,
    t0_k: float = 255.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate surface temperature C_s * dT_s/dt = F_in - (1 - eps/2) * sigma * T_s^4 via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    c_s = validate_finite(heat_capacity_j_per_m2_k, "heat_capacity_j_per_m2_k", positive=True)
    s0 = validate_finite(solar_constant_w_m2, "solar_constant_w_m2", positive=True)
    alpha = validate_finite(albedo, "albedo", nonnegative=True)
    if alpha >= 1.0:
        raise ValueError("albedo must be < 1")
    eps = validate_finite(greenhouse_emissivity, "greenhouse_emissivity", nonnegative=True)
    if eps > 1.0:
        raise ValueError("greenhouse_emissivity must be <= 1")
    temp = validate_finite(t0_k, "t0_k", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    f_in = 0.25 * s0 * (1.0 - alpha)
    eff_eps = 1.0 - 0.5 * eps
    dt = t_end / n_steps
    q_net = 0.0
    e0 = c_s * temp
    max_energy_error = 0.0

    def _net_flux(t_val: float) -> float:
        return f_in - eff_eps * STEFAN_BOLTZMANN * (t_val**4)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "temperature_k": temp,
                "net_flux_w_m2": _net_flux(temp),
            }
        )

    for step in range(1, n_steps + 1):
        f1 = _net_flux(temp)
        f2 = _net_flux(temp + 0.5 * dt * (f1 / c_s))
        f3 = _net_flux(temp + 0.5 * dt * (f2 / c_s))
        f4 = _net_flux(temp + dt * (f3 / c_s))

        dq = (dt / 6.0) * (f1 + 2.0 * f2 + 2.0 * f3 + f4)
        temp += dq / c_s
        q_net += dq

        max_energy_error = max(max_energy_error, abs((c_s * temp - q_net) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "temperature_k": temp,
                    "net_flux_w_m2": _net_flux(temp),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "temperature_k": temp,
        "net_flux_w_m2": _net_flux(temp),
        "absorbed_flux_w_m2": f_in,
        "max_energy_error_j_per_m2": max_energy_error,
        "samples": numbered_observations(samples),
    }
