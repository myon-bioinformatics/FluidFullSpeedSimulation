"""Foot-rooted bipedal gait axis variations (stdlib kinematic poses).

Plants a stance foot as the base and builds a 2D leg skeleton upward
(foot → knee → hip → swing knee → swing foot, plus a trunk tip). Sixteen
named walking styles vary trunk lean, hip height, stride, knee bend, toe
rise and asymmetry while preserving segment lengths and keeping the
stance foot fixed.
"""

from __future__ import annotations

import math
from typing import Any, Sequence


# Named gait styles from common locomotion vocabulary (walk … sprint).
# Each preset is an axis recipe relative to a planted stance foot.
GAIT_AXIS_PRESETS: dict[str, dict[str, float]] = {
    "walk": {"trunk_lean_deg": 6.0, "hip_height": 0.92, "stride": 0.45, "swing_clearance": 0.06, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "march": {"trunk_lean_deg": 0.0, "hip_height": 0.95, "stride": 0.32, "swing_clearance": 0.48, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "stride": {"trunk_lean_deg": 14.0, "hip_height": 0.90, "stride": 0.72, "swing_clearance": 0.04, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "shuffle": {"trunk_lean_deg": 12.0, "hip_height": 0.84, "stride": 0.14, "swing_clearance": 0.0, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 0.6},
    "stroll": {"trunk_lean_deg": 2.0, "hip_height": 0.93, "stride": 0.38, "swing_clearance": 0.08, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "wander": {"trunk_lean_deg": -4.0, "hip_height": 0.92, "stride": 0.34, "swing_clearance": 0.16, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "limp": {"trunk_lean_deg": -8.0, "hip_height": 0.86, "stride": 0.40, "swing_clearance": 0.10, "toe_rise": 0.0, "asymmetry": 0.35, "knee_outward": 0.8},
    "sidle": {"trunk_lean_deg": 0.0, "hip_height": 0.78, "stride": 0.10, "swing_clearance": 0.02, "toe_rise": 0.0, "asymmetry": 0.15, "knee_outward": -1.0},
    "slink": {"trunk_lean_deg": 36.0, "hip_height": 0.52, "stride": 0.58, "swing_clearance": 0.05, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "skip": {"trunk_lean_deg": 0.0, "hip_height": 0.98, "stride": 0.28, "swing_clearance": 0.52, "toe_rise": 0.04, "asymmetry": 0.0, "knee_outward": 1.0},
    "tiptoe": {"trunk_lean_deg": 0.0, "hip_height": 0.96, "stride": 0.24, "swing_clearance": 0.05, "toe_rise": 0.10, "asymmetry": 0.0, "knee_outward": 1.0},
    "flounce": {"trunk_lean_deg": -10.0, "hip_height": 0.91, "stride": 0.50, "swing_clearance": 0.42, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "jog": {"trunk_lean_deg": 12.0, "hip_height": 0.88, "stride": 0.50, "swing_clearance": 0.18, "toe_rise": 0.02, "asymmetry": 0.0, "knee_outward": 1.0},
    "run": {"trunk_lean_deg": 26.0, "hip_height": 0.80, "stride": 0.66, "swing_clearance": 0.24, "toe_rise": 0.02, "asymmetry": 0.0, "knee_outward": 1.0},
    "dash": {"trunk_lean_deg": 42.0, "hip_height": 0.68, "stride": 0.54, "swing_clearance": 0.14, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
    "sprint": {"trunk_lean_deg": 58.0, "hip_height": 0.62, "stride": 0.82, "swing_clearance": 0.20, "toe_rise": 0.0, "asymmetry": 0.0, "knee_outward": 1.0},
}

_PRESET_KEYS = frozenset({"trunk_lean_deg", "hip_height", "stride", "swing_clearance", "toe_rise", "asymmetry", "knee_outward"})


def list_gait_styles() -> list[str]:
    """Return the named foot-rooted gait styles in chart order."""
    return list(GAIT_AXIS_PRESETS)


def gait_axis_preset(style: str) -> dict[str, float]:
    """Return a copy of the axis recipe for ``style``."""
    if style not in GAIT_AXIS_PRESETS:
        raise ValueError(f"unknown gait style {style!r}; expected one of {list_gait_styles()}")
    return dict(GAIT_AXIS_PRESETS[style])


def _finite(value: Any, name: str, *, low: float | None = None, high: float | None = None) -> float:
    if type(value) not in (int, float) or isinstance(value, bool):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if low is not None and out < low:
        raise ValueError(f"{name} must be >= {low}")
    if high is not None and out > high:
        raise ValueError(f"{name} must be <= {high}")
    return out


def _positive(value: Any, name: str) -> float:
    out = _finite(value, name)
    if out <= 0.0:
        raise ValueError(f"{name} must be positive")
    return out


_Point = tuple[float, float]


def _circle_point(
    start: _Point, end: _Point, first: float, second: float, side: float,
) -> _Point:
    """One intersection of two meeting circles, signed by the chord cross product."""
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = math.hypot(dx, dy)
    if distance == 0.0:
        # Equal concentric circles admit any direction.
        return start[0] + (first if side >= 0 else -first), start[1]
    ux, uy = dx / distance, dy / distance
    along = 0.5 * (distance + (first - second) * (first + second) / distance)
    height = math.sqrt(max(0.0, (first - along) * (first + along)))
    if side < 0:
        height = -height
    return start[0] + along * ux - height * uy, start[1] + along * uy + height * ux


def _reachable_hip(
    target: _Point, stance: _Point, swing: _Point, inner: float, outer: float,
) -> _Point:
    """Keep both feet and select the nearest hip in their shared reach."""
    feet = (stance, swing)
    if all(inner <= math.dist(target, foot) <= outer for foot in feet):
        return target

    # On a smooth boundary the closest point is the radial projection.
    for foot, other in ((stance, swing), (swing, stance)):
        distance = math.dist(target, foot)
        if inner <= distance <= outer:
            continue
        radius = inner if distance < inner else outer
        if distance == 0.0:
            point = (foot[0], foot[1] + radius)
        else:
            scale = radius / distance
            point = (foot[0] + (target[0] - foot[0]) * scale,
                     foot[1] + (target[1] - foot[1]) * scale)
        if foot == other or inner <= math.dist(point, other) <= outer:
            return point

    # Otherwise both constraints bind. Reuse the knee circle geometry.
    # Allowed stride and clearance bound span by hypot(1.5, 1) * outer,
    # so the two outer circles always meet.
    span = math.dist(stance, swing)
    candidates = []
    for a in (inner, outer):
        for b in (inner, outer):
            if abs(a - b) <= span <= a + b:
                candidates.extend(_circle_point(stance, swing, a, b, side) for side in (1, -1))
    return min(candidates, key=lambda point: (math.dist(point, target), -point[1]))


def _axis_dict(axes: dict[str, float] | None, style: str | None) -> dict[str, float]:
    if style is not None and axes is not None:
        raise ValueError("pass style or axes, not both")
    if axes is not None:
        if not isinstance(axes, dict) or set(axes) - _PRESET_KEYS:
            raise ValueError(f"axes must use only keys {_PRESET_KEYS}")
        base = gait_axis_preset("walk")
        for key, value in axes.items():
            if key in ("hip_height", "stride", "swing_clearance", "toe_rise", "asymmetry"):
                base[key] = _finite(value, key, low=0.0, high=1.5 if key == "stride" else 1.0)
            elif key == "trunk_lean_deg":
                base[key] = _finite(value, key, low=-90.0, high=90.0)
            else:
                base[key] = _finite(value, key)
        return base
    return gait_axis_preset(style if style is not None else "walk")


def _pose_from_axes(
    axes: dict[str, float],
    *,
    thigh_length: float,
    shank_length: float,
    trunk_length: float,
    phase: float,
) -> dict[str, Any]:
    max_leg = thigh_length + shank_length
    toe = axes["toe_rise"] * shank_length
    stance_foot = (0.0, toe)
    # Asymmetry shifts the hip over the stance foot and shortens effective height.
    asym = axes["asymmetry"]
    hip_h = max(axes["hip_height"] * max_leg * (1.0 - 0.25 * asym), 0.05 * max_leg)
    # Phase 0 = mid-stance shape; phase advances the swing foot along the stride.
    stride = axes["stride"] * max_leg
    swing_x = stride * math.sin(math.pi * phase)
    # Limp: shorter swing reach on the impaired side.
    if asym > 0.0:
        swing_x *= 1.0 - 0.45 * asym
    clearance = axes["swing_clearance"] * max_leg * abs(math.sin(math.pi * phase))
    # Skip/tiptoe keep a residual clearance even at phase 0.
    if phase == 0.0 and axes["swing_clearance"] > 0.4:
        clearance = axes["swing_clearance"] * max_leg * 0.55
    swing_foot = (swing_x, toe + clearance)
    hip_x = 0.35 * swing_x + asym * 0.15 * max_leg
    hip = _reachable_hip(
        (hip_x, hip_h + toe), stance_foot, swing_foot,
        abs(thigh_length - shank_length), max_leg,
    )
    outward = axes["knee_outward"]
    stance_knee = _circle_point(stance_foot, hip, shank_length, thigh_length, outward)
    swing_knee = _circle_point(swing_foot, hip, shank_length, thigh_length, outward)
    lean = math.radians(axes["trunk_lean_deg"])
    # Trunk tip from hip along the body axis (0° = upright +y, +lean toward +x).
    trunk_tip = (hip[0] + trunk_length * math.sin(lean), hip[1] + trunk_length * math.cos(lean))

    nodes = {
        "stance_foot": list(stance_foot),
        "stance_knee": list(stance_knee),
        "hip": list(hip),
        "swing_knee": list(swing_knee),
        "swing_foot": list(swing_foot),
        "trunk_tip": list(trunk_tip),
    }
    segments = [
        ("stance_shank", stance_foot, stance_knee, shank_length),
        ("stance_thigh", stance_knee, hip, thigh_length),
        ("swing_thigh", hip, swing_knee, thigh_length),
        ("swing_shank", swing_knee, swing_foot, shank_length),
        ("trunk", hip, trunk_tip, trunk_length),
    ]
    length_errors = []
    for _name, a, b, expected in segments:
        length_errors.append(abs(math.hypot(b[0] - a[0], b[1] - a[1]) - expected))
    return {
        "nodes": nodes,
        "axes": {
            "trunk_lean_deg": axes["trunk_lean_deg"],
            "hip_height": hip[1] - toe,
            "stride": swing_foot[0] - stance_foot[0],
            "swing_clearance": swing_foot[1] - toe,
            "toe_rise": toe,
            "asymmetry": asym,
        },
        "max_length_error": max(length_errors) if length_errors else 0.0,
    }


def _style_label(style: str | None, axes: dict[str, float] | None) -> str:
    if axes is not None:
        return "custom"
    return style if style is not None else "walk"


def simulate_foot_gait_pose(
    style: str | None = None,
    *,
    axes: dict[str, float] | None = None,
    thigh_length: float = 1.0,
    shank_length: float = 1.0,
    trunk_length: float = 0.6,
    phase: float = 0.5,
) -> dict[str, Any]:
    """Build a pose with both feet preserved and hip height reported after reach correction."""
    thigh = _positive(thigh_length, "thigh_length")
    shank = _positive(shank_length, "shank_length")
    trunk = _positive(trunk_length, "trunk_length")
    ph = _finite(phase, "phase", low=0.0, high=1.0)
    recipe = _axis_dict(axes, style)
    pose = _pose_from_axes(recipe, thigh_length=thigh, shank_length=shank, trunk_length=trunk, phase=ph)
    return {
        "style": _style_label(style, axes),
        "thigh_length": thigh,
        "shank_length": shank,
        "trunk_length": trunk,
        "phase": ph,
        "stance_foot": list(pose["nodes"]["stance_foot"]),
        **pose,
    }


def simulate_foot_gait_cycle(
    style: str | None = None,
    *,
    axes: dict[str, float] | None = None,
    thigh_length: float = 1.0,
    shank_length: float = 1.0,
    trunk_length: float = 0.6,
    steps: int = 16,
) -> dict[str, Any]:
    """Sample a half-cycle of swing phases with the stance foot planted."""
    if type(steps) is not int or not (2 <= steps <= 240):
        raise ValueError("steps must be an integer in 2..240")
    thigh = _positive(thigh_length, "thigh_length")
    shank = _positive(shank_length, "shank_length")
    trunk = _positive(trunk_length, "trunk_length")
    recipe = _axis_dict(axes, style)
    frames = []
    max_length_error = 0.0
    planted = None
    for i in range(steps):
        phase = i / (steps - 1)
        pose = _pose_from_axes(recipe, thigh_length=thigh, shank_length=shank, trunk_length=trunk, phase=phase)
        foot = pose["nodes"]["stance_foot"]
        if planted is None:
            planted = list(foot)
        elif foot != planted:
            raise RuntimeError("stance foot must remain planted across the cycle")
        max_length_error = max(max_length_error, pose["max_length_error"])
        frames.append({"step": i, "phase": phase, "nodes": pose["nodes"], "axes": pose["axes"]})
    return {
        "style": _style_label(style, axes),
        "thigh_length": thigh,
        "shank_length": shank,
        "trunk_length": trunk,
        "steps": steps,
        "stance_foot": planted,
        "max_length_error": max_length_error,
        "frames": frames,
    }


def simulate_gait_style_gallery(
    styles: Sequence[str] | None = None,
    *,
    thigh_length: float = 1.0,
    shank_length: float = 1.0,
    trunk_length: float = 0.6,
    phase: float = 0.5,
) -> dict[str, Any]:
    """Pose every named gait style (or a subset) with a shared foot base."""
    names = list(styles) if styles is not None else list_gait_styles()
    if not names:
        raise ValueError("styles must be non-empty")
    poses = []
    max_length_error = 0.0
    base_foot = None
    for name in names:
        pose = simulate_foot_gait_pose(
            name,
            thigh_length=thigh_length,
            shank_length=shank_length,
            trunk_length=trunk_length,
            phase=phase,
        )
        if base_foot is None:
            base_foot = pose["stance_foot"]
        max_length_error = max(max_length_error, pose["max_length_error"])
        poses.append(pose)
    return {
        "styles": names,
        "stance_foot": base_foot,
        "max_length_error": max_length_error,
        "poses": poses,
    }
