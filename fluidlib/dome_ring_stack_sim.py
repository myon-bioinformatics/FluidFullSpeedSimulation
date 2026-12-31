"""Discrete ring-stacking simulation for a spherical dome shell (github.io #1118, FFS layer).

The closed-form membrane forces (meridional/hoop sign change, ring tension)
live in SSIS; this module is the numerical side only.  A meridional strip of
the shell is cut into ``rings`` courses between the springing angle and the
crown.  Each course weighs in proportion to its circumference
(``sin(phi)``, ``phi`` from the vertical axis), and the thrust line of the
strip is the funicular polygon of those weights under a horizontal thrust
``H`` (supplied at the springing by a chain/buttress and, while stacking, at
the open top ring by hoop compression).  For every stacking stage -- courses
laid from the springing upward, top ring still open -- ``H`` is chosen to
minimise the largest thrust-line eccentricity (golden-section search; the
objective is convex because each eccentricity is affine in ``H``).  A stage
is self-supporting when the thrust line stays inside the shell thickness
and no bed joint needs more friction than is available; herringbone bonding
is modelled only as a multiplier on the available friction, not as geometry.

All quantities are normalised (unit shell density and strip width); no
building-specific dimensions are baked in.
"""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

_MAX_RINGS = 4096


def _stage(
    joints: list[tuple[float, float, float]],
    segments: list[tuple[float, float, float]],
    top_y: float,
    half_thickness: float,
) -> tuple[float, float, float]:
    """Best horizontal thrust for one stacking stage.

    ``joints`` are (phi, x, y) from the open top down to the springing;
    ``segments`` are (weight, centroid_x, centroid_y) of the laid courses.
    Returns (H, max |eccentricity| / half_thickness, max required friction).
    """
    # Per joint: vertical load above it and the load moment about it.
    rows = []
    for phi, x, y in joints:
        vertical = 0.0
        moment = 0.0
        for weight, cx, cy in segments:
            if cy > y + 1e-12:
                vertical += weight
                moment += weight * (x - cx)
        rows.append((phi, y, vertical, moment))

    def worst_ratio(h: float) -> float:
        worst = 0.0
        for _phi, y, vertical, moment in rows:
            normal = math.hypot(h, vertical)
            if normal == 0.0:
                continue
            ecc = abs(moment - h * (top_y - y)) / normal
            worst = max(worst, ecc / half_thickness)
        return worst

    total_weight = sum(w for w, _cx, _cy in segments)
    lo, hi = 0.0, max(total_weight, 1e-12)
    inv_phi = (math.sqrt(5.0) - 1.0) / 2.0
    a, b = lo, hi
    c = b - inv_phi * (b - a)
    d = a + inv_phi * (b - a)
    for _ in range(200):
        if worst_ratio(c) < worst_ratio(d):
            b, d = d, c
            c = b - inv_phi * (b - a)
        else:
            a, c = c, d
            d = a + inv_phi * (b - a)
    h_best = 0.5 * (a + b)

    max_friction = 0.0
    for phi, _y, vertical, _moment in rows:
        if vertical <= 0.0:
            continue  # open top joint: no laid course above it yet
        # Resultant (h_best, -vertical) against the radial bed joint:
        # tangent (cos phi, -sin phi), normal (sin phi, cos phi).
        along = h_best * math.cos(phi) + vertical * math.sin(phi)
        across = h_best * math.sin(phi) - vertical * math.cos(phi)
        if along > 0.0:
            max_friction = max(max_friction, abs(across) / along)
    return h_best, worst_ratio(h_best), max_friction


def simulate_dome_ring_stack(
    rings: int = 24,
    *,
    radius_m: float = 10.0,
    thickness_ratio: float = 0.08,
    springing_angle_deg: float = 90.0,
    friction_coefficient: float = 0.6,
    herringbone_bonus: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Stack dome courses ring by ring and test each open stage.

    ``thickness_ratio`` is shell thickness / radius.  Outcome is
    ``self_supporting`` when every stage (including the closed shell) keeps
    the thrust line inside the thickness without slipping, else
    ``needs_centering`` with the first failing stage reported.
    """
    n = validate_positive_int(rings, "rings")
    if n > _MAX_RINGS:
        raise ValueError(f"rings must be <= {_MAX_RINGS}")
    radius = validate_finite(radius_m, "radius_m", positive=True)
    ratio = validate_finite(thickness_ratio, "thickness_ratio", positive=True)
    if ratio >= 1.0:
        raise ValueError("thickness_ratio must be < 1")
    springing = validate_finite(
        springing_angle_deg, "springing_angle_deg", positive=True
    )
    if springing > 90.0:
        raise ValueError("springing_angle_deg must be <= 90")
    mu = validate_finite(
        friction_coefficient, "friction_coefficient", nonnegative=True
    )
    bonus = validate_finite(herringbone_bonus, "herringbone_bonus", nonnegative=True)
    sample_count = validate_nonnegative_int(sample_count, "sample_count")
    mu_available = mu * (1.0 + bonus)
    half_thickness = 0.5 * ratio * radius

    phi_max = math.radians(springing)
    dphi = phi_max / n
    # Joint angles from crown (0) to springing; segment i sits between
    # joint i and joint i+1, centroid at its mid angle.
    joint_phi = [i * dphi for i in range(n + 1)]
    segments_all = []
    for i in range(n):
        mid = (i + 0.5) * dphi
        weight = math.sin(mid) * dphi * radius  # circumference factor, normalised
        segments_all.append((weight, radius * math.sin(mid), radius * math.cos(mid)))

    stages: list[dict[str, Any]] = []
    first_failure = None
    worst_ratio_overall = 0.0
    max_friction_overall = 0.0
    final_h = 0.0
    # Stage k: the k lowest courses are laid (indices n-k .. n-1); the open
    # top joint is joint n-k.  Stage n is the closed shell.
    for k in range(1, n + 1):
        top_index = n - k
        joints = [
            (phi, radius * math.sin(phi), radius * math.cos(phi))
            for phi in joint_phi[top_index:]
        ]
        segments = segments_all[top_index:]
        top_y = joints[0][2]
        h_best, ratio_worst, friction = _stage(
            joints, segments, top_y, half_thickness
        )
        ok = ratio_worst <= 1.0 and friction <= mu_available
        if not ok and first_failure is None:
            first_failure = k
        worst_ratio_overall = max(worst_ratio_overall, ratio_worst)
        max_friction_overall = max(max_friction_overall, friction)
        final_h = h_best
        stages.append({
            "stage": k,
            "top_angle_deg": math.degrees(joint_phi[top_index]),
            "horizontal_thrust": h_best,
            "max_eccentricity_ratio": ratio_worst,
            "max_required_friction": friction,
            "self_supporting": ok,
        })

    total_weight = sum(w for w, _cx, _cy in segments_all)
    samples = stages if not sample_count else [
        stages[round(i * (n - 1) / max(sample_count - 1, 1))]
        for i in range(min(sample_count, n))
    ]
    return {
        "rings": n,
        "radius_m": radius,
        "thickness_ratio": ratio,
        "springing_angle_deg": springing,
        "friction_coefficient": mu,
        "herringbone_bonus": bonus,
        "available_friction": mu_available,
        "outcome": "self_supporting" if first_failure is None else "needs_centering",
        "first_failing_stage": first_failure,
        "total_weight_normalised": total_weight,
        # Chain/buttress must supply the closed shell's horizontal thrust;
        # per unit circumference at the springing this is H / (2*pi*R*sin).
        "springing_thrust_normalised": final_h,
        "chain_tension_per_unit_length": final_h
        / (2.0 * math.pi * radius * math.sin(phi_max)),
        "worst_eccentricity_ratio": worst_ratio_overall,
        "closed_eccentricity_ratio": stages[-1]["max_eccentricity_ratio"],
        "max_required_friction": max_friction_overall,
        "stages": numbered_observations(samples),
    }
