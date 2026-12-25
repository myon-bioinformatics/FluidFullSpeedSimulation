"""Discrete-step weak-acid strong-base titration curve and buffer capacity simulation."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

K_W = 1.0e-14


def simulate_acid_base_titration(
    max_v_base_ml: float = 50.0,
    steps: int = 200,
    *,
    c_acid_mol_l: float = 0.1,
    v_acid_ml: float = 25.0,
    c_base_mol_l: float = 0.1,
    ka: float = 1.8e-5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Step added strong base volume Vb and track pH, charge residual, and max d(pH)/dVb."""
    v_max = validate_finite(max_v_base_ml, "max_v_base_ml", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    ca = validate_finite(c_acid_mol_l, "c_acid_mol_l", positive=True)
    va = validate_finite(v_acid_ml, "v_acid_ml", positive=True)
    cb = validate_finite(c_base_mol_l, "c_base_mol_l", positive=True)
    ka_val = validate_finite(ka, "ka", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dv = v_max / n_steps
    max_res = 0.0
    max_slope = 0.0
    steepest_v = 0.0
    prev_ph: float | None = None

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []

    final_ph = 0.0
    for step in range(n_steps + 1):
        vb = step * dv
        v_tot = va + vb
        ca_eff = (ca * va) / v_tot
        cb_eff = (cb * vb) / v_tot

        def _res(ph: float) -> float:
            h = 10.0 ** (-ph)
            return (h + cb_eff) - (K_W / h + ca_eff * ka_val / (h + ka_val))

        lo, hi = 0.0, 14.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if _res(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        ph = 0.5 * (lo + hi)
        max_res = max(max_res, abs(_res(ph)))
        if prev_ph is not None:
            slope = (ph - prev_ph) / dv
            if slope > max_slope:
                max_slope = slope
                steepest_v = vb - 0.5 * dv
        prev_ph = ph
        final_ph = ph

        if step in sample_idx:
            samples.append({"v_base_ml": vb, "ph": ph})

    return {
        "final_ph": final_ph,
        "steepest_v_base_ml": steepest_v,
        "max_slope_ph_per_ml": max_slope,
        "max_charge_residual": max_res,
        "samples": numbered_observations(samples),
    }
