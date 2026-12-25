"""Discrete-time RK4 simulation for nephron filtration, reabsorption, and urea recycling."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_nephron_urea_recycling(
    duration_min: float = 120.0,
    steps: int = 1200,
    *,
    plasma_volume_l: float = 3.0,
    production_rate_mmol_per_min: float = 0.3,
    gfr_l_per_min: float = 0.12,
    reabsorption_fraction: float = 0.5,
    recycle_fraction: float = 0.4,
    medullary_return_rate_per_min: float = 0.2,
    c_plasma0_mmol_per_l: float = 2.0,
    m_medulla0_mmol: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate plasma + medullary urea recycling and excretion via RK4."""
    t_end = validate_finite(duration_min, "duration_min", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    v_p = validate_finite(plasma_volume_l, "plasma_volume_l", positive=True)
    prod = validate_finite(production_rate_mmol_per_min, "production_rate_mmol_per_min", nonnegative=True)
    gfr = validate_finite(gfr_l_per_min, "gfr_l_per_min", positive=True)
    reabs = validate_finite(reabsorption_fraction, "reabsorption_fraction", nonnegative=True)
    recyc = validate_finite(recycle_fraction, "recycle_fraction", nonnegative=True)
    k_ret = validate_finite(medullary_return_rate_per_min, "medullary_return_rate_per_min", positive=True)
    c0 = validate_finite(c_plasma0_mmol_per_l, "c_plasma0_mmol_per_l", nonnegative=True)
    m_m = validate_finite(m_medulla0_mmol, "m_medulla0_mmol", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if reabs >= 1.0:
        raise ValueError("reabsorption_fraction must be < 1.0")
    if recyc > 1.0:
        raise ValueError("recycle_fraction must be <= 1.0")

    m_p = v_p * c0
    m_ex = 0.0
    m_total0 = m_p + m_m
    dt = t_end / n_steps
    max_err = 0.0

    def _deriv(mp: float, mm: float) -> tuple[float, float, float]:
        cp = mp / v_p
        filtered = gfr * cp
        excreted = (1.0 - reabs) * filtered
        reabsorbed = reabs * filtered
        to_medulla = recyc * reabsorbed
        direct_return = (1.0 - recyc) * reabsorbed
        medulla_return = k_ret * mm
        dmp = prod - filtered + direct_return + medulla_return
        dmm = to_medulla - medulla_return
        return dmp, dmm, excreted

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_min": 0.0,
                "plasma_urea_mmol_per_l": m_p / v_p,
                "medulla_urea_mmol": m_m,
                "excreted_urea_mmol": m_ex,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(m_p, m_m)
        k2 = _deriv(m_p + 0.5 * dt * k1[0], m_m + 0.5 * dt * k1[1])
        k3 = _deriv(m_p + 0.5 * dt * k2[0], m_m + 0.5 * dt * k2[1])
        k4 = _deriv(m_p + dt * k3[0], m_m + dt * k3[1])

        m_p += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        m_m += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        m_ex += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        t_now = step * dt
        expected_total = m_total0 + prod * t_now
        max_err = max(max_err, abs((m_p + m_m + m_ex) - expected_total))
        if step in sample_idx:
            samples.append(
                {
                    "time_min": t_now,
                    "plasma_urea_mmol_per_l": m_p / v_p,
                    "medulla_urea_mmol": m_m,
                    "excreted_urea_mmol": m_ex,
                }
            )

    return {
        "plasma_urea_mmol_per_l": m_p / v_p,
        "medulla_urea_mmol": m_m,
        "excreted_urea_mmol": m_ex,
        "max_mass_balance_error": max_err,
        "samples": numbered_observations(samples),
    }
