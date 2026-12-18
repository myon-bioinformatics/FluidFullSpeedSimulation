"""Discrete kinematic acceptance for four classical teaching mechanisms.

Closed-form geometry only (no dynamics loop, no GIF). Each helper returns
named phase poses that still projections can show side by side.
"""

from __future__ import annotations

import math
from typing import Any

from .simulation_inputs import validate_finite


def governor_sleeve(
    theta_rad: float,
    *,
    arm_m: float = 1.0,
    closed_height_m: float = 0.4,
) -> dict[str, float]:
    """Crossed-arm centrifugal governor: ball angle → sleeve height.

    ``theta_rad`` is the half-angle from the vertical (0 = balls in).
    Linkage lifts the sliding sleeve as the balls swing out.
    """
    theta = validate_finite(theta_rad, "theta_rad")
    if not 0.0 <= theta <= math.pi / 2.0:
        raise ValueError("theta_rad must be in [0, π/2]")
    arm = validate_finite(arm_m, "arm_m", positive=True)
    base = validate_finite(closed_height_m, "closed_height_m", positive=True)
    ball_radius = arm * math.sin(theta)
    sleeve_rise = arm * (1.0 - math.cos(theta))
    sleeve_height = base + sleeve_rise
    return {
        "theta_rad": theta,
        "ball_radius_m": ball_radius,
        "sleeve_height_m": sleeve_height,
        "sleeve_rise_m": sleeve_rise,
    }


def sector_rack(
    crank_rad: float,
    *,
    crank_m: float = 0.25,
    sector_radius_m: float = 0.8,
) -> dict[str, float]:
    """Crank-disk → slotted arm → toothed sector → rack displacement.

    Small-angle map: arm swing ≈ (crank/sector)·sin(crank_angle), rack arc
    follows the sector angle. Teaching acceptance, not a full tooth mesh.
    """
    phi = validate_finite(crank_rad, "crank_rad")
    crank = validate_finite(crank_m, "crank_m", positive=True)
    sector = validate_finite(sector_radius_m, "sector_radius_m", positive=True)
    if crank >= sector:
        raise ValueError("crank_m must be < sector_radius_m")
    arm_angle = math.asin(max(-1.0, min(1.0, (crank / sector) * math.sin(phi))))
    rack_m = sector * arm_angle
    return {
        "crank_rad": phi,
        "arm_rad": arm_angle,
        "rack_m": rack_m,
    }


def treadle_flywheel(
    treadle_rad: float,
    *,
    treadle_m: float = 0.5,
    crank_m: float = 0.2,
) -> dict[str, float]:
    """Treadle rock → connecting-rod crank angle on a flywheel.

    ``treadle_rad`` is the pedal angle about its hinge (0 = mid). The crank
    angle follows asin((treadle_m/crank_m)·sin(treadle)) clipped to the
    reachable arc.
    """
    alpha = validate_finite(treadle_rad, "treadle_rad")
    treadle = validate_finite(treadle_m, "treadle_m", positive=True)
    crank = validate_finite(crank_m, "crank_m", positive=True)
    ratio = (treadle / crank) * math.sin(alpha)
    if abs(ratio) > 1.0:
        raise ValueError("treadle pose is outside the crank reach")
    crank_angle = math.asin(ratio)
    return {
        "treadle_rad": alpha,
        "crank_rad": crank_angle,
        "flywheel_rad": crank_angle,
    }


def balance_rider(
    load_n: float,
    *,
    load_arm_m: float = 0.2,
    rider_n: float = 1.0,
) -> dict[str, float]:
    """Differential weighing beam: rider position for torque balance.

    Equilibrium: load_n · load_arm_m = rider_n · rider_arm_m.
    """
    load = validate_finite(load_n, "load_n", positive=True)
    arm = validate_finite(load_arm_m, "load_arm_m", positive=True)
    rider = validate_finite(rider_n, "rider_n", positive=True)
    rider_arm = (load * arm) / rider
    return {
        "load_n": load,
        "load_arm_m": arm,
        "rider_n": rider,
        "rider_arm_m": rider_arm,
        "moment_n_m": load * arm,
    }


def simulate_classical_mechanisms() -> dict[str, Any]:
    """Named phase poses for the four teaching mechanisms (still snapshots)."""
    governor = {
        "内寄せ": governor_sleeve(0.15),
        "外開き": governor_sleeve(0.85),
    }
    sector = {
        "ラック左": sector_rack(-math.pi / 2),
        "ラック右": sector_rack(math.pi / 2),
    }
    treadle = {
        "踏込み": treadle_flywheel(-0.35),
        "戻り": treadle_flywheel(0.35),
    }
    balance = {
        "軽い荷": balance_rider(0.5),
        "重い荷": balance_rider(2.0),
    }
    return {
        "governor": governor,
        "sector_rack": sector,
        "treadle": treadle,
        "balance": balance,
    }
