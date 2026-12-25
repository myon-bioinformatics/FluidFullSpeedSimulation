"""Discrete-step capillary oxygen unloading simulation with Bohr-shifted Hill curve."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_capillary_oxygen_unload(
    transit_time_s: float = 0.75,
    steps: int = 300,
    *,
    arterial_po2_mmhg: float = 95.0,
    ph_arterial: float = 7.4,
    ph_venous: float = 7.35,
    unload_rate_ml_per_dl_s: float = 6.5,
    p50_ref_mmhg: float = 26.8,
    bohr_coeff: float = -0.48,
    hill_n: float = 2.8,
    o2_capacity_ml_per_dl: float = 20.1,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Step blood through a tissue capillary with Bohr pH shift and O2 unloading."""
    t_end = validate_finite(transit_time_s, "transit_time_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    po2_art = validate_finite(arterial_po2_mmhg, "arterial_po2_mmhg", positive=True)
    ph_a = validate_finite(ph_arterial, "ph_arterial", positive=True)
    ph_v = validate_finite(ph_venous, "ph_venous", positive=True)
    rate = validate_finite(unload_rate_ml_per_dl_s, "unload_rate_ml_per_dl_s", nonnegative=True)
    p50_ref = validate_finite(p50_ref_mmhg, "p50_ref_mmhg", positive=True)
    bohr = validate_finite(bohr_coeff, "bohr_coeff")
    n = validate_finite(hill_n, "hill_n", positive=True)
    cap = validate_finite(o2_capacity_ml_per_dl, "o2_capacity_ml_per_dl", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    def _p50(ph_val: float) -> float:
        return p50_ref * (10.0 ** (bohr * (ph_val - 7.4)))

    def _sat(po2: float, p50: float) -> float:
        p_n = po2**n
        return p_n / (p50**n + p_n)

    p50_art = _p50(ph_a)
    o2_art = cap * _sat(po2_art, p50_art)
    if rate * t_end >= o2_art:
        raise ValueError("total O2 unloaded exceeds arterial O2 content")

    dt = t_end / n_steps
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []

    po2_cur = po2_art
    sat_cur = _sat(po2_art, p50_art)
    o2_cur = o2_art
    for step in range(n_steps + 1):
        frac = step / n_steps
        t_now = step * dt
        ph_now = ph_a + (ph_v - ph_a) * frac
        p50_now = _p50(ph_now)
        o2_target = o2_art - rate * t_now
        sat_target = o2_target / cap
        po2_cur = p50_now * ((sat_target / (1.0 - sat_target)) ** (1.0 / n))
        sat_cur = _sat(po2_cur, p50_now)
        o2_cur = cap * sat_cur
        max_err = max(max_err, abs(o2_cur - o2_target))

        if step in sample_idx:
            samples.append({"time_s": t_now, "po2_mmhg": po2_cur, "saturation": sat_cur, "o2_ml_per_dl": o2_cur})

    return {
        "venous_po2_mmhg": po2_cur,
        "venous_saturation": sat_cur,
        "o2_extracted_ml_per_dl": o2_art - o2_cur,
        "max_o2_balance_error": max_err,
        "samples": numbered_observations(samples),
    }
