"""Minimal 4-stage heat-pump / air-conditioner cycle conservation model."""

from __future__ import annotations


def simulate_heat_pump(
    *,
    q_cold_w: float = 2800.0,
    work_w: float = 700.0,
    t_indoor_c: float = 27.0,
    t_outdoor_c: float = 35.0,
    t_evap_c: float = 5.0,
    t_comp_c: float = 65.0,
    t_cond_c: float = 40.0,
) -> dict:
    """Compute first-law energy balance (Q_H = Q_L + W) and cooling COP."""
    if q_cold_w < 0 or work_w <= 0:
        raise ValueError("q_cold_w must be >= 0 and work_w > 0")
    if not (t_evap_c < t_indoor_c and t_outdoor_c < t_comp_c and t_evap_c < t_cond_c < t_comp_c):
        raise ValueError("stage temperatures must preserve heat-transfer direction")

    q_hot_w = q_cold_w + work_w
    cop_cooling = q_cold_w / work_w
    t_l_k = t_indoor_c + 273.15
    t_h_k = t_outdoor_c + 273.15
    carnot_cop = (t_l_k / (t_h_k - t_l_k)) if t_h_k > t_l_k else float("inf")

    return {
        "q_cold_w": q_cold_w,
        "work_w": work_w,
        "q_hot_w": q_hot_w,
        "cop_cooling": cop_cooling,
        "carnot_cop_limit": carnot_cop,
        "energy_conserved": abs(q_hot_w - (q_cold_w + work_w)) < 1e-12,
        "stages_c": {
            "evaporator_out": t_evap_c,
            "compressor_out": t_comp_c,
            "condenser_out": t_cond_c,
            "expansion_out": t_evap_c,
        },
    }
