"""Discrete kinematic acceptance: straight lines from pure rotation.

Teaching snapshots for Oldham, scissor lift, Hoeken linkage, and Cardan
gear. Closed-form geometry only (no dynamics GIF). Pure Cardan diameter
identities live in Aoi; physics parameter refs live in SciSeqInfSuites.
"""

from __future__ import annotations

import math
from typing import Any

from .simulation_inputs import validate_finite, validate_positive_int


def oldham_mid_disc(
    crank_rad: float,
    *,
    offset_m: float = 0.05,
) -> dict[str, float]:
    """Oldham coupling mid-disc pose for parallel shaft offset.

    Input and output shafts stay 1:1 in angle. The floating disc center sits
    halfway between shafts and slides on crossed tongues.
    """
    theta = validate_finite(crank_rad, "crank_rad")
    offset = validate_finite(offset_m, "offset_m", positive=True)
    # Mid-disc center orbits the midpoint with radius offset/2.
    cx = 0.5 * offset * math.cos(theta)
    cy = 0.5 * offset * math.sin(theta)
    return {
        "crank_rad": theta,
        "output_rad": theta,
        "mid_x_m": cx,
        "mid_y_m": cy,
        "mid_radius_m": 0.5 * offset,
        "speed_ratio": 1.0,
    }


def scissor_height(
    open_rad: float,
    *,
    arm_m: float = 0.4,
    stages: int = 2,
) -> dict[str, float]:
    """Lazy-tong / scissor lift height from opening angle.

    ``open_rad`` is the half-angle of each X from the horizontal (0 flat).
    Height for ``stages`` X-pairs: h = stages · 2 · arm · sin(open).
    """
    theta = validate_finite(open_rad, "open_rad")
    if not 0.0 < theta < math.pi / 2.0:
        raise ValueError("open_rad must be in (0, π/2)")
    arm = validate_finite(arm_m, "arm_m", positive=True)
    n = validate_positive_int(stages, "stages")
    height = n * 2.0 * arm * math.sin(theta)
    span = 2.0 * arm * math.cos(theta)
    return {
        "open_rad": theta,
        "arm_m": arm,
        "stages": float(n),
        "height_m": height,
        "base_span_m": span,
    }


def hoeken_coupler(
    crank_rad: float,
    *,
    crank_m: float = 1.0,
    coupler_m: float = 2.5,
    rocker_m: float = 2.5,
    ground_m: float = 2.0,
) -> dict[str, float]:
    """Approximate Hoeken coupler point from a planar four-bar.

    Standard teaching ratios (crank:coupler:rocker:ground ≈ 1:2.5:2.5:2).
    Coupler point is taken at mid-coupler; the nearly-straight segment is the
    acceptance target, not a proof of exact linearity.
    """
    theta = validate_finite(crank_rad, "crank_rad")
    a = validate_finite(crank_m, "crank_m", positive=True)
    b = validate_finite(coupler_m, "coupler_m", positive=True)
    c = validate_finite(rocker_m, "rocker_m", positive=True)
    d = validate_finite(ground_m, "ground_m", positive=True)

    # Freudenstein / law of cosines for open-assembly rocker angle.
    # Pivot A at (0,0), crank to B; ground D at (d,0); rocker C from D.
    bx = a * math.cos(theta)
    by = a * math.sin(theta)
    # Distance from B to D:
    p = math.hypot(bx - d, by)
    if p <= 0.0 or p >= b + c or p <= abs(b - c):
        raise ValueError("crank pose is outside the linkage reach")
    # Angle at D in triangle BDC:
    cos_d = (c * c + p * p - b * b) / (2.0 * c * p)
    cos_d = max(-1.0, min(1.0, cos_d))
    ang_bd = math.atan2(by, bx - d)
    # Open assembly: rocker above the BD line.
    psi = ang_bd + math.acos(cos_d)
    cx = d + c * math.cos(psi)
    cy = c * math.sin(psi)
    # Mid-coupler as teaching coupler point.
    px = 0.5 * (bx + cx)
    py = 0.5 * (by + cy)
    return {
        "crank_rad": theta,
        "coupler_x_m": px,
        "coupler_y_m": py,
        "rocker_rad": psi,
    }


def cardan_rim_point(
    roll_rad: float,
    *,
    ring_radius_m: float = 1.0,
) -> dict[str, float]:
    """Cardan / Tusi couple: rim point of R/2 gear inside radius-R ring.

    Exact identity: the rim point travels on a diameter (y = 0 for the
    horizontal diameter embedding). Discrete samples accept |y| ≈ 0.
    """
    phi = validate_finite(roll_rad, "roll_rad")
    r = validate_finite(ring_radius_m, "ring_radius_m", positive=True)
    # Fixed circle radius a = r, rolling radius b = r/2.
    # Hypocycloid: x = (a-b) cos φ + b cos((a-b)/b φ)
    #              y = (a-b) sin φ - b sin((a-b)/b φ)
    # With a = 2b: x = r cos φ, y = 0.
    x = r * math.cos(phi)
    y = r * 0.5 * math.sin(phi) - r * 0.5 * math.sin(phi)  # identically 0
    # Keep the algebraic path explicit for acceptance (not the simplified line):
    a = r
    b = 0.5 * r
    x_raw = (a - b) * math.cos(phi) + b * math.cos((a - b) / b * phi)
    y_raw = (a - b) * math.sin(phi) - b * math.sin((a - b) / b * phi)
    return {
        "roll_rad": phi,
        "x_m": x_raw,
        "y_m": y_raw,
        "line_x_m": x,
        "line_y_m": y,
        "dev_from_diameter_m": abs(y_raw),
    }


def simulate_rotation_line_mechanisms() -> dict[str, Any]:
    """Named endpoint / sample poses for the four rotation→line mechanisms."""
    oldham = {
        "位相0": oldham_mid_disc(0.0),
        "位相π/2": oldham_mid_disc(math.pi / 2),
    }
    scissor = {
        "低い": scissor_height(0.25),
        "高い": scissor_height(0.85),
    }
    # Coupler samples in the teaching crank window (open assembly; x falls with θ).
    hoeken = {
        "位相−": hoeken_coupler(-0.4),
        "位相＋": hoeken_coupler(0.4),
    }
    cardan = {
        "左端": cardan_rim_point(math.pi),
        "右端": cardan_rim_point(0.0),
    }
    return {
        "oldham": oldham,
        "scissor": scissor,
        "hoeken": hoeken,
        "cardan": cardan,
    }


def cardan_diameter_error(*, samples: int = 64, ring_radius_m: float = 1.0) -> float:
    """Max |y| over a full roll — teaching acceptance of the diameter identity."""
    n = validate_positive_int(samples, "samples")
    if n < 8:
        raise ValueError("samples must be >= 8")
    err = 0.0
    for k in range(n + 1):
        phi = 2.0 * math.pi * k / n
        pose = cardan_rim_point(phi, ring_radius_m=ring_radius_m)
        err = max(err, pose["dev_from_diameter_m"])
    return err
