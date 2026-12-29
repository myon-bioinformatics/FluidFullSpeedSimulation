"""Discrete trapezoidal integration of isothermal Van der Waals gas compression."""

import math
from typing import Any

from fluidlib.exam_science_common import R_GAS
from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)



def simulate_van_der_waals_compression(
    steps: int = 1000,
    *,
    v_initial_m3_per_mol: float = 2.0e-3,
    v_final_m3_per_mol: float = 5.0e-4,
    temperature_k: float = 300.0,
    a_pa_m6_per_mol2: float = 0.3658,
    b_m3_per_mol: float = 4.267e-5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate isothermal work W = -int P(V) dV for a Van der Waals real gas."""
    n_steps = validate_positive_int(steps, "steps")
    v0 = validate_finite(v_initial_m3_per_mol, "v_initial_m3_per_mol", positive=True)
    v1 = validate_finite(v_final_m3_per_mol, "v_final_m3_per_mol", positive=True)
    temp = validate_finite(temperature_k, "temperature_k", positive=True)
    a = validate_finite(a_pa_m6_per_mol2, "a_pa_m6_per_mol2", positive=True)
    b = validate_finite(b_m3_per_mol, "b_m3_per_mol", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if v0 <= b or v1 <= b:
        raise ValueError("molar volumes must exceed covolume b_m3_per_mol")

    def _pressure(vm: float) -> float:
        return (R_GAS * temp) / (vm - b) - a / (vm * vm)

    dv = (v1 - v0) / n_steps
    work_j = 0.0
    v_cur = v0
    p_cur = _pressure(v_cur)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"molar_volume_m3_per_mol": v_cur, "pressure_pa": p_cur, "work_j": work_j})

    for step in range(1, n_steps + 1):
        v_next = v0 + step * dv
        p_next = _pressure(v_next)
        work_j += -0.5 * (p_cur + p_next) * dv
        v_cur, p_cur = v_next, p_next
        if step in sample_idx:
            samples.append({"molar_volume_m3_per_mol": v_cur, "pressure_pa": p_cur, "work_j": work_j})

    exact_work_j = R_GAS * temp * math.log((v0 - b) / (v1 - b)) + a * (1.0 / v0 - 1.0 / v1)

    return {
        "final_pressure_pa": p_cur,
        "work_done_on_gas_j": work_j,
        "exact_work_j": exact_work_j,
        "work_error_j": abs(work_j - exact_work_j),
        "samples": numbered_observations(samples),
    }
