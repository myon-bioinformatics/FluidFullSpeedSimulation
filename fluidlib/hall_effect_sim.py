"""Discrete-time RK4 simulation for Hall electric-field buildup to drift equilibrium."""

from typing import Any

from . import E_CHARGE
from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_hall_charge_buildup(
    duration_s: float = 4.0e-12,
    steps: int = 1000,
    *,
    current_a: float = 0.05,
    bz_tesla: float = 0.8,
    width_m: float = 0.01,
    thickness_m: float = 0.001,
    carrier_density_per_m3: float = 1.0e21,
    carrier_charge_c: float = E_CHARGE,
    mobility_m2_per_vs: float = 0.14,
    permittivity_f_per_m: float = 8.8541878128e-12,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate transverse Hall field relaxation eps * dEy/dt = sigma * (vd*Bz - Ey) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    curr = validate_finite(current_a, "current_a")
    bz = validate_finite(bz_tesla, "bz_tesla")
    w = validate_finite(width_m, "width_m", positive=True)
    d = validate_finite(thickness_m, "thickness_m", positive=True)
    n = validate_finite(carrier_density_per_m3, "carrier_density_per_m3", positive=True)
    q = validate_finite(carrier_charge_c, "carrier_charge_c")
    if q == 0.0:
        raise ValueError("carrier_charge_c must be non-zero")
    mu = validate_finite(mobility_m2_per_vs, "mobility_m2_per_vs", positive=True)
    eps = validate_finite(permittivity_f_per_m, "permittivity_f_per_m", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    v_drift = curr / (n * abs(q) * w * d)
    e_target = v_drift * bz
    sigma = n * abs(q) * mu
    rate = sigma / eps
    dt = t_end / n_steps
    ey = 0.0

    def _dey(cur_ey: float) -> float:
        return rate * (e_target - cur_ey)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "hall_field_v_per_m": ey, "hall_voltage_v": ey * w})

    for step in range(1, n_steps + 1):
        k1 = _dey(ey)
        k2 = _dey(ey + 0.5 * dt * k1)
        k3 = _dey(ey + 0.5 * dt * k2)
        k4 = _dey(ey + dt * k3)
        ey += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "hall_field_v_per_m": ey,
                    "hall_voltage_v": ey * w,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "hall_field_v_per_m": ey,
        "hall_voltage_v": ey * w,
        "equilibrium_voltage_v": e_target * w,
        "samples": numbered_observations(samples),
    }
