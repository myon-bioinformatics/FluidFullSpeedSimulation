"""Discrete-time RK4 simulation for a Joule-heated radiative filament."""

from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

STEFAN_BOLTZMANN = 5.670374419e-8


def simulate_joule_radiative(
    duration_s: float = 20.0,
    steps: int = 1000,
    *,
    current_a: float = 2.0,
    resistance_ohm: float = 10.0,
    emissivity: float = 0.8,
    area_m2: float = 1.0e-4,
    t_ambient_k: float = 300.0,
    t0_k: float = 300.0,
    heat_capacity_j_per_k: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate C dT/dt = I^2 R - eps * sigma * A * (T^4 - T_env^4) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    curr = validate_finite(current_a, "current_a")
    res = validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    eps = validate_finite(emissivity, "emissivity", positive=True)
    if eps > 1.0:
        raise ValueError("emissivity must be <= 1.0")
    area = validate_finite(area_m2, "area_m2", positive=True)
    t_env = validate_finite(t_ambient_k, "t_ambient_k", positive=True)
    temp = validate_finite(t0_k, "t0_k", positive=True)
    c_th = validate_finite(heat_capacity_j_per_k, "heat_capacity_j_per_k", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    power_in = curr * curr * res
    rad_coeff = eps * STEFAN_BOLTZMANN * area
    t_env4 = t_env**4
    dt = t_end / n_steps
    e0 = c_th * temp
    q_in = 0.0
    q_rad = 0.0
    max_err_j = 0.0

    def _deriv(st: float) -> tuple[float, float]:
        p_rad = rad_coeff * (st**4 - t_env4)
        return (power_in - p_rad) / c_th, p_rad

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "temperature_k": temp, "heat_radiated_j": q_rad})

    for step in range(1, n_steps + 1):
        k1 = _deriv(temp)
        k2 = _deriv(temp + 0.5 * dt * k1[0])
        k3 = _deriv(temp + 0.5 * dt * k2[0])
        k4 = _deriv(temp + dt * k3[0])

        temp += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        q_in += power_in * dt
        q_rad += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        max_err_j = max(max_err_j, abs((c_th * temp - e0) - (q_in - q_rad)))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "temperature_k": temp, "heat_radiated_j": q_rad})

    return {
        "temperature_k": temp,
        "heat_input_j": q_in,
        "heat_radiated_j": q_rad,
        "max_energy_error_j": max_err_j,
        "samples": samples,
    }
