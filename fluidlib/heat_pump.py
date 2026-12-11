"""Steady, four-stage heat-pump cycle (two ideal ambient reservoirs)."""

from __future__ import annotations

import math

from . import load_thermal_reference


def _power(value: float, name: str) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    return value


def simulate_heat_pump(
    *,
    q_cold_w: float = 2800.0,
    work_w: float = 700.0,
    q_hot_w: float | None = None,
    t_indoor_c: float = 27.0,
    t_outdoor_c: float = 35.0,
    t_evap_c: float = 5.0,
    t_comp_c: float = 65.0,
    t_cond_c: float = 40.0,
) -> dict:
    """Validate a positive-lift cooling cycle; report cooling and heating COP.

    The Carnot bounds use the indoor/outdoor reservoirs, not refrigerant outlet
    temperatures. The heating COP is the heat delivered by this same cycle,
    not a reverse-mode simulation. If provided, q_hot_w is an independent
    heat-flow input checked against the first law (one rounding ulp).
    """
    q_cold_w = _power(q_cold_w, "q_cold_w")
    work_w = _power(work_w, "work_w")
    if q_cold_w < 0 or work_w <= 0:
        raise ValueError("q_cold_w must be >= 0 and work_w > 0")

    reference = load_thermal_reference()
    heating_limit = reference.carnot_heating_cop(t_indoor_c, t_outdoor_c)
    # Reuse the SSIS temperature-domain checks for the refrigerant stages too.
    reference.carnot_efficiency(t_evap_c, t_cond_c)
    reference.carnot_efficiency(t_cond_c, t_comp_c)
    if not t_evap_c < t_indoor_c < t_outdoor_c < t_cond_c < t_comp_c:
        raise ValueError("stage temperatures must preserve heat-transfer direction")

    # COP_cooling = COP_heating - 1 = COP_heating * T_cold/T_hot.
    # The ratio form avoids cancellation as the heating limit approaches one.
    cooling_limit = ((t_indoor_c + 273.15) / (t_outdoor_c + 273.15)) * heating_limit
    if not math.isfinite(cooling_limit) or cooling_limit <= 0:
        raise ValueError("cooling COP limit is not representable")

    expected_hot = q_cold_w + work_w
    if not math.isfinite(expected_hot):
        raise ValueError("total heat flow is not representable")
    q_hot_w = expected_hot if q_hot_w is None else _power(q_hot_w, "q_hot_w")
    if q_hot_w < max(q_cold_w, work_w) or not math.isclose(
        q_hot_w, expected_hot, rel_tol=0.0, abs_tol=math.ulp(expected_hot)
    ):
        raise ValueError("first law: q_hot_w must equal q_cold_w + work_w")

    cop_cooling = q_cold_w / work_w
    cop_heating = q_hot_w / work_w
    for cop, limit in ((cop_cooling, cooling_limit), (cop_heating, heating_limit)):
        if not math.isfinite(cop) or (
            cop > limit and not math.isclose(cop, limit, rel_tol=1e-12, abs_tol=0.0)
        ):
            raise ValueError("second law: COP exceeds the Carnot limit")

    return {
        "q_cold_w": q_cold_w,
        "work_w": work_w,
        "q_hot_w": q_hot_w,
        "cop_cooling": cop_cooling,
        "cop_heating": cop_heating,
        "carnot_cop_limit": cooling_limit,
        "carnot_heating_cop_limit": heating_limit,
        "energy_conserved": True,
        "second_law_satisfied": True,
        "stages_c": {
            "evaporator_out": t_evap_c,
            "compressor_out": t_comp_c,
            "condenser_out": t_cond_c,
            "expansion_out": t_evap_c,
        },
    }
