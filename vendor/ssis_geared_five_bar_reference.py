"""Canonical owner: SciSeqInfSuites ``ssislib/geared_five_bar_reference.py`` (vendored with local ``_finite`` for FFSS; pin de8f474cbc22).

Independent geared five-bar pen kinematics (stdlib only).

Equal gears meshed 1:1 opposite; two equal cranks and two equal coupler bars;
pen at the coupler joint. Phase offset Δφ = 2π · slipped_teeth / N.

Geometry closed form only — no GIF / discrete board animation (FFSS) and no
pure C₄ / tooth-counting algebra beyond the phase map (Aoi).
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
DEFAULT_PIVOT_SEPARATION_M = 1.0
DEFAULT_CRANK_M = 0.30
DEFAULT_COUPLER_M = 1.40


def phase_offset_rad(
    slipped_teeth: float = 0.0,
    *,
    teeth: int = DEFAULT_TEETH,
) -> float:
    """Return Δφ = 2π · slipped_teeth / N for the driven gear."""
    if type(teeth) is not int or teeth < 2:
        raise ValueError("teeth must be an int >= 2")
    slipped = _finite(slipped_teeth, "slipped_teeth")
    return 2.0 * math.pi * slipped / float(teeth)


def _circle_intersection(
    ax: float,
    ay: float,
    bx: float,
    by: float,
    radius: float,
    *,
    assembly: int,
) -> tuple[float, float]:
    """Return one intersection of two equal-radius circles (closed form)."""
    dx = bx - ax
    dy = by - ay
    dist = math.hypot(dx, dy)
    if dist < 1e-15:
        raise ValueError("crank pins coincide; linkage singular")
    if dist > 2.0 * radius + 1e-12:
        raise ValueError("coupler bars cannot reach between crank pins")
    half = 0.5 * dist
    # Clamp tiny negative disc from roundoff.
    disc = max(0.0, radius * radius - half * half)
    h = math.sqrt(disc)
    mx = ax + 0.5 * dx
    my = ay + 0.5 * dy
    ux = -dy / dist
    uy = dx / dist
    sign = 1.0 if assembly >= 0 else -1.0
    return mx + sign * h * ux, my + sign * h * uy


def pen_position(
    drive_angle_rad: float,
    *,
    slipped_teeth: float = 0.0,
    teeth: int = DEFAULT_TEETH,
    pivot_separation_m: float = DEFAULT_PIVOT_SEPARATION_M,
    crank_m: float = DEFAULT_CRANK_M,
    coupler_m: float = DEFAULT_COUPLER_M,
    assembly: int = 1,
) -> dict[str, float]:
    """Return pen (x, y) for drive angle θ and gear-2 slip.

    Left pivot at (−s/2, 0), right at (+s/2, 0). Drive crank angle θ (CCW from
    +x). Opposite 1:1 mesh with zero slip uses θ_right = π − θ so the pins are
    mirror images and the pen rides the midline (x ≈ 0). Nonzero slip adds
    Δφ = 2π · slipped_teeth / N to the right crank.
    """
    theta = _finite(drive_angle_rad, "drive_angle_rad")
    sep = _finite(pivot_separation_m, "pivot_separation_m", positive=True)
    crank = _finite(crank_m, "crank_m", positive=True)
    coupler = _finite(coupler_m, "coupler_m", positive=True)
    if type(assembly) is not int or assembly == 0:
        raise ValueError("assembly must be a nonzero int")
    delta = phase_offset_rad(slipped_teeth, teeth=teeth)
    theta_l = theta
    theta_r = math.pi - theta + delta
    half = 0.5 * sep
    ax = -half + crank * math.cos(theta_l)
    ay = crank * math.sin(theta_l)
    bx = half + crank * math.cos(theta_r)
    by = crank * math.sin(theta_r)
    px, py = _circle_intersection(ax, ay, bx, by, coupler, assembly=assembly)
    return {
        "x_m": px,
        "y_m": py,
        "drive_angle_rad": theta,
        "right_crank_angle_rad": theta_r,
        "phase_offset_rad": delta,
        "slipped_teeth": float(slipped_teeth),
        "left_pin_x_m": ax,
        "left_pin_y_m": ay,
        "right_pin_x_m": bx,
        "right_pin_y_m": by,
    }


def sample_path(
    *,
    slipped_teeth: float = 0.0,
    teeth: int = DEFAULT_TEETH,
    samples: int = 64,
    **kwargs,
) -> dict[str, float]:
    """Sample one drive revolution and return path diagnostics.

    Zero slip → max |x| near 0 (vertical line). Half-turn slip (N/2 teeth) →
    elevated figure-eight: mean x ≈ 0, x(θ+π) ≈ −x(θ), y(θ+π) ≈ y(θ),
    signed area ≈ 0 (opposing lobes), and two x-axis midline crossings.
    """
    if type(samples) is not int or samples < 8:
        raise ValueError("samples must be an int >= 8")
    xs: list[float] = []
    ys: list[float] = []
    for i in range(samples):
        theta = 2.0 * math.pi * i / samples
        row = pen_position(theta, slipped_teeth=slipped_teeth, teeth=teeth, **kwargs)
        xs.append(row["x_m"])
        ys.append(row["y_m"])
    n = len(xs)
    max_abs_x = max(abs(x) for x in xs)
    max_abs_y = max(abs(y) for y in ys)
    mean_x = sum(xs) / n
    mean_y = sum(ys) / n
    # Green signed area; figure-eight lobes cancel toward 0.
    signed_area = 0.5 * sum(
        xs[i] * ys[(i + 1) % n] - xs[(i + 1) % n] * ys[i] for i in range(n)
    )
    x_zero_crossings = sum(
        1 for i in range(n) if xs[i] * xs[(i + 1) % n] < 0.0
    )
    # Left-right map under half-turn of the drive.
    a0 = pen_position(0.0, slipped_teeth=slipped_teeth, teeth=teeth, **kwargs)
    a_pi = pen_position(math.pi, slipped_teeth=slipped_teeth, teeth=teeth, **kwargs)
    return {
        "slipped_teeth": float(slipped_teeth),
        "max_abs_x_m": max_abs_x,
        "max_abs_y_m": max_abs_y,
        "mean_x_m": mean_x,
        "mean_y_m": mean_y,
        "signed_area_m2": signed_area,
        "x_zero_crossings": float(x_zero_crossings),
        "half_turn_x_sum_m": a0["x_m"] + a_pi["x_m"],
        "half_turn_y_diff_m": a0["y_m"] - a_pi["y_m"],
        "phase_offset_rad": phase_offset_rad(slipped_teeth, teeth=teeth),
    }
