"""Discrete-time Velocity Verlet simulation for rigid-body rolling on an incline."""

import math
from typing import Any

from .exam_science_common import EXAM_GRAVITY_MPS2
from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_rolling_incline(
    duration_s: float = 0.9,
    steps: int = 1000,
    *,
    mass_kg: float = 1.0,
    radius_m: float = 0.1,
    shape_factor: float = 0.5,
    incline_deg: float = 30.0,
    length_m: float = 2.0,
    g_mps2: float = EXAM_GRAVITY_MPS2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate rolling-without-slipping down an incline via Velocity Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    r = validate_finite(radius_m, "radius_m", positive=True)
    c_shape = validate_finite(shape_factor, "shape_factor", nonnegative=True)
    angle = validate_finite(incline_deg, "incline_deg", positive=True)
    if angle >= 90.0:
        raise ValueError("incline_deg must be in (0, 90)")
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    sin_th = math.sin(math.radians(angle))
    accel = (g * sin_th) / (1.0 + c_shape)
    dt = t_end / n_steps
    s = 0.0
    v = 0.0

    def _energy(ps: float, pv: float) -> tuple[float, float, float, float]:
        ke_trans = 0.5 * m * pv * pv
        ke_rot = c_shape * ke_trans
        pe = m * g * (length - ps) * sin_th
        return ke_trans, ke_rot, pe, ke_trans + ke_rot + pe

    _, _, _, e0 = _energy(s, v)
    max_energy_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "distance_m": s,
                "speed_mps": v,
                "angular_speed_rad_s": v / r,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        s = s + v * dt + 0.5 * accel * dt * dt
        v = v + accel * dt
        _, _, _, total_e = _energy(s, v)
        max_energy_error = max(max_energy_error, abs(total_e - e0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "distance_m": s,
                    "speed_mps": v,
                    "angular_speed_rad_s": v / r,
                    "total_energy_j": total_e,
                }
            )

    ke_t, ke_r, pe_f, e_f = _energy(s, v)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "distance_m": s,
        "speed_mps": v,
        "angular_speed_rad_s": v / r,
        "translational_ke_j": ke_t,
        "rotational_ke_j": ke_r,
        "potential_energy_j": pe_f,
        "initial_energy_j": e0,
        "total_energy_j": e_f,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
