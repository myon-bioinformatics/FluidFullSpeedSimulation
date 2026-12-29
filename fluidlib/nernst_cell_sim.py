"""Discrete-time RK4 simulation for Nernst concentration cell discharge."""

import math
from typing import Any

from .exam_science_common import FARADAY_C_PER_MOL, R_GAS
from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int



def simulate_nernst_cell_discharge(
    duration_s: float = 100.0,
    steps: int = 1000,
    *,
    c_anode_m: float = 0.01,
    c_cathode_m: float = 1.0,
    valence_z: int = 2,
    temp_k: float = 298.15,
    vol_l: float = 1.0,
    load_ohm: float = 10.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate concentration cell discharge across a resistive load via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    ca = validate_finite(c_anode_m, "c_anode_m", positive=True)
    cc = validate_finite(c_cathode_m, "c_cathode_m", positive=True)
    z = validate_positive_int(valence_z, "valence_z")
    temp = validate_finite(temp_k, "temp_k", positive=True)
    vol = validate_finite(vol_l, "vol_l", positive=True)
    r_load = validate_finite(load_ohm, "load_ohm", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    total_c = ca + cc
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _voltage(sca: float, scc: float) -> float:
        return ((R_GAS * temp) / (z * FARADAY_C_PER_MOL)) * math.log(scc / sca)

    def _deriv(sca: float, scc: float) -> tuple[float, float]:
        current = _voltage(sca, scc) / r_load
        dc = current / (z * FARADAY_C_PER_MOL * vol)
        return dc, -dc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "c_anode_m": ca,
                "c_cathode_m": cc,
                "e_cell_v": _voltage(ca, cc),
            }
        )

    for step in range(1, n_steps + 1):
        ca, cc = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (ca, cc), dt)

        max_mass_error = max(max_mass_error, abs((ca + cc) - total_c))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "c_anode_m": ca,
                    "c_cathode_m": cc,
                    "e_cell_v": _voltage(ca, cc),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_anode_m": ca,
        "c_cathode_m": cc,
        "e_cell_v": _voltage(ca, cc),
        "max_mass_error_m": max_mass_error,
        "samples": numbered_observations(samples),
    }
