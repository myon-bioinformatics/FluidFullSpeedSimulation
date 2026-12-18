"""Discrete resistive-network acceptance for Famous Circuits lessons.

Kirchhoff / Wheatstone algebra lives in Aoi. Device closed forms live in
SciSeqInfSuites. Here we accept conserved branch currents on a tiny bridge
and still lesson steps (no 3D board, no SPICE).
"""

from __future__ import annotations

from typing import Any

from .simulation_inputs import validate_finite


def wheatstone_bridge(
    *,
    v_source_v: float = 5.0,
    r1_ohm: float = 1000.0,
    r2_ohm: float = 1000.0,
    r3_ohm: float = 1000.0,
    r4_ohm: float = 1000.0,
) -> dict[str, float]:
    """Series dividers on two legs; bridge voltage between midpoints.

    Leg A: R1 (top) / R2 (bottom). Leg B: R3 (top) / R4 (bottom).
    """
    vs = validate_finite(v_source_v, "v_source_v")
    r1 = validate_finite(r1_ohm, "r1_ohm", positive=True)
    r2 = validate_finite(r2_ohm, "r2_ohm", positive=True)
    r3 = validate_finite(r3_ohm, "r3_ohm", positive=True)
    r4 = validate_finite(r4_ohm, "r4_ohm", positive=True)
    va = vs * r2 / (r1 + r2)
    vb = vs * r4 / (r3 + r4)
    i_a = vs / (r1 + r2)
    i_b = vs / (r3 + r4)
    return {
        "v_source_v": vs,
        "v_a_v": va,
        "v_b_v": vb,
        "v_bridge_v": va - vb,
        "i_a_a": i_a,
        "i_b_a": i_b,
        "i_total_a": i_a + i_b,
        "balance_ratio_error": abs(r1 / r2 - r3 / r4),
    }


def ideal_full_wave_rectifier(v_in_v: float, *, v_forward_v: float = 0.0) -> dict[str, float]:
    """Ideal full-wave |V| minus optional diode drop (teaching clip)."""
    vin = validate_finite(v_in_v, "v_in_v")
    vf = validate_finite(v_forward_v, "v_forward_v", nonnegative=True)
    mag = abs(vin)
    vout = mag - vf if mag > vf else 0.0
    return {
        "v_in_v": vin,
        "v_out_v": vout,
        "v_forward_v": vf,
    }


def simulate_famous_circuit_cases() -> dict[str, Any]:
    """Balanced vs unbalanced Wheatstone plus rectifier polarity pair."""
    return {
        "wheatstone": {
            "平衡": wheatstone_bridge(),
            "不平衡": wheatstone_bridge(r4_ohm=1200.0),
        },
        "rectifier": {
            "正入力": ideal_full_wave_rectifier(3.0, v_forward_v=0.7),
            "負入力": ideal_full_wave_rectifier(-3.0, v_forward_v=0.7),
        },
    }
