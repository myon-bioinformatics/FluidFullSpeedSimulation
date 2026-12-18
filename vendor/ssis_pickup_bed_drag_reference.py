"""Independent pickup-bed / tailgate drag closed-form reference (stdlib only).

Control-volume style Cd estimates for tailgate-up (capped recirculating bed)
vs tailgate-down (open cavity, larger wake). Discrete 2D wake acceptance
belongs in FluidFullSpeedSimulation; math propositions belong in Aoi.

Canonical owner: SciSeqInfSuites ``ssislib/pickup_bed_drag_reference.py``.
"""

from __future__ import annotations

import math


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value


def bed_drag_coefficients(
    *,
    frontal_area_m2: float = 2.5,
    bed_depth_m: float = 0.5,
    bed_length_m: float = 1.8,
    dynamic_pressure_pa: float = 600.0,
    cd_cabin: float = 0.45,
    cd_open_bed_2d: float = 0.35,
    cd_capped_bed_2d: float = 0.12,
    finite_span_factor: float = 0.15,
) -> dict[str, float]:
    """Return Cd and drag for tailgate up vs down (2D crude + 3D-corrected).

    The 2D momentum-deficit contrast exaggerates ΔCd (tweet ~32%). Multiplying
    the bed contribution by ``finite_span_factor`` brings relative ΔCd into the
    wind-tunnel band ~1–8%.
    """
    area = _finite(frontal_area_m2, "frontal_area_m2", positive=True)
    _finite(bed_depth_m, "bed_depth_m", positive=True)
    _finite(bed_length_m, "bed_length_m", positive=True)
    q = _finite(dynamic_pressure_pa, "dynamic_pressure_pa", positive=True)
    cd0 = _finite(cd_cabin, "cd_cabin", positive=True)
    cd_open = _finite(cd_open_bed_2d, "cd_open_bed_2d", nonnegative=True)
    cd_cap = _finite(cd_capped_bed_2d, "cd_capped_bed_2d", nonnegative=True)
    span = _finite(finite_span_factor, "finite_span_factor", positive=True)
    if span > 1.0:
        raise ValueError("finite_span_factor must be in (0, 1]")

    cd_down_2d = cd0 + cd_open
    cd_up_2d = cd0 + cd_cap
    delta_2d = (cd_down_2d - cd_up_2d) / cd_up_2d

    cd_down_3d = cd0 + span * cd_open
    cd_up_3d = cd0 + span * cd_cap
    delta_3d = (cd_down_3d - cd_up_3d) / cd_up_3d

    # dynamic_pressure_pa is ½ρU², so D = q A Cd.
    drag_up = q * area * cd_up_3d
    drag_down = q * area * cd_down_3d
    return {
        "cd_tailgate_up_2d": cd_up_2d,
        "cd_tailgate_down_2d": cd_down_2d,
        "relative_delta_cd_2d": delta_2d,
        "cd_tailgate_up_3d": cd_up_3d,
        "cd_tailgate_down_3d": cd_down_3d,
        "relative_delta_cd_3d": delta_3d,
        "drag_up_n": drag_up,
        "drag_down_n": drag_down,
        "drag_increase_n": drag_down - drag_up,
    }


def tweet_bands() -> dict[str, float]:
    """Return the qualitative bands cited in the pickup-tailgate tweet."""
    row = bed_drag_coefficients()
    return {
        "two_d_relative_delta": row["relative_delta_cd_2d"],
        "three_d_relative_delta": row["relative_delta_cd_3d"],
        "two_d_band_lo": 0.25,
        "two_d_band_hi": 0.45,
        "three_d_band_lo": 0.01,
        "three_d_band_hi": 0.08,
    }
