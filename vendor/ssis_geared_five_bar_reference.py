"""Independent geared five-bar coupler closed-form reference (stdlib only).

Two equal gears (1:1 opposite), equal cranks, equal coupler bars; pen at the
floating joint. Phase offset Δφ = 2π · slipped_teeth / N. Discrete pose stills
belong in FFSS; phase algebra belongs in Aoi. Canonical owner: SciSeqInfSuites
``ssislib/geared_five_bar_reference.py`` (vendored with local ``_finite``).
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


DEFAULT_TEETH = 16
DEFAULT_GEAR_SEP_M = 1.0
DEFAULT_CRANK_M = 0.35
DEFAULT_BAR_M = 0.95


def phase_offset_rad(slipped_teeth: int, *, teeth: int = DEFAULT_TEETH) -> float:
    """Return drive phase so 0 teeth is mirrored (line) and N/2 is anti-phased.

    Gear 2 angle is −θ + Δφ. Mirrored cranks need Δφ = π; each slipped tooth
    adds 2π/N from that teaching zero.
    """
    if type(slipped_teeth) is not int:
        raise ValueError("slipped_teeth must be int")
    n = teeth
    if type(n) is not int or n <= 0:
        raise ValueError("teeth must be a positive int")
    if not 0 <= slipped_teeth <= n:
        raise ValueError("slipped_teeth must be in [0, teeth]")
    return math.pi + 2.0 * math.pi * slipped_teeth / n


def pen_pose(
    drive_rad: float,
    *,
    slipped_teeth: int = 0,
    teeth: int = DEFAULT_TEETH,
    gear_sep_m: float = DEFAULT_GEAR_SEP_M,
    crank_m: float = DEFAULT_CRANK_M,
    bar_m: float = DEFAULT_BAR_M,
) -> dict[str, float]:
    """Return pen (x,y) for equal-gear five-bar at drive angle θ.

    Gear centres at (−s/2, 0) and (+s/2, 0). Gear 1 drives CCW at θ; gear 2
    CW at −θ + Δφ. Coupler bars of length L meet at the pen.
    """
    theta = _finite(drive_rad, "drive_rad")
    s = _finite(gear_sep_m, "gear_sep_m", positive=True)
    a = _finite(crank_m, "crank_m", positive=True)
    L = _finite(bar_m, "bar_m", positive=True)
    dphi = phase_offset_rad(slipped_teeth, teeth=teeth)
    c1x = -0.5 * s + a * math.cos(theta)
    c1y = a * math.sin(theta)
    c2x = 0.5 * s + a * math.cos(-theta + dphi)
    c2y = a * math.sin(-theta + dphi)
    # Intersection of two circles (c1,L) and (c2,L); take the upper solution.
    dx = c2x - c1x
    dy = c2y - c1y
    d = math.hypot(dx, dy)
    if d <= 0.0 or d > 2.0 * L:
        raise ValueError("coupler bars do not intersect for this pose")
    mid = 0.5 * d
    h = math.sqrt(max(0.0, L * L - mid * mid))
    mx = c1x + dx * mid / d
    my = c1y + dy * mid / d
    ux = -dy / d
    uy = dx / d
    # Prefer the joint farther from the gear axis (teaching "pen" above).
    px_a, py_a = mx + h * ux, my + h * uy
    px_b, py_b = mx - h * ux, my - h * uy
    if py_a >= py_b:
        px, py = px_a, py_a
    else:
        px, py = px_b, py_b
    return {
        "drive_rad": theta,
        "phase_rad": dphi,
        "slipped_teeth": float(slipped_teeth),
        "pen_x_m": px,
        "pen_y_m": py,
        "crank1_x_m": c1x,
        "crank1_y_m": c1y,
        "crank2_x_m": c2x,
        "crank2_y_m": c2y,
    }


def line_vs_figure_eight_sample(
    *,
    teeth: int = DEFAULT_TEETH,
    samples: int = 24,
) -> dict[str, float]:
    """Compare max |x| for 0-slip (line) vs N/2-slip (figure-eight)."""
    if type(samples) is not int or samples < 4:
        raise ValueError("samples must be int >= 4")
    half = teeth // 2
    xs0 = []
    xs_half = []
    for i in range(samples):
        th = 2.0 * math.pi * i / samples
        xs0.append(abs(pen_pose(th, slipped_teeth=0, teeth=teeth)["pen_x_m"]))
        xs_half.append(abs(pen_pose(th, slipped_teeth=half, teeth=teeth)["pen_x_m"]))
    return {
        "max_abs_x_line_m": max(xs0),
        "max_abs_x_eight_m": max(xs_half),
        "line_narrower": max(xs0) < max(xs_half),
        "half_teeth": float(half),
    }
