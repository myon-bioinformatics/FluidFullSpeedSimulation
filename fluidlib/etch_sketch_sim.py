"""Discrete 2-dial stylus kinematics and progressive shake-erase simulation for a virtual Etch A Sketch."""

import math
from typing import Any
from .observation_axis import numbered_observations



def _validate_finite(name: str, value: float) -> float:
    val = float(value)
    if not math.isfinite(val):
        raise ValueError(f"{name} must be finite, got {value!r}")
    return val


def _validate_positive(name: str, value: float) -> float:
    val = _validate_finite(name, value)
    if val <= 0.0:
        raise ValueError(f"{name} must be > 0, got {value!r}")
    return val


def _validate_nonnegative(name: str, value: float) -> float:
    val = _validate_finite(name, value)
    if val < 0.0:
        raise ValueError(f"{name} must be >= 0, got {value!r}")
    return val


def _consume_backlash(
    delta: float,
    last_dir: int,
    slack: float,
    backlash_rad: float,
) -> tuple[float, int, float, bool]:
    """Consume gear backlash deadzone when dial rotation reverses direction."""
    if delta == 0.0 or backlash_rad <= 0.0:
        return delta, last_dir, slack, False

    direction = 1 if delta > 0.0 else -1
    triggered = False
    if last_dir != 0 and direction != last_dir:
        slack = backlash_rad
        triggered = True

    mag = abs(delta)
    if slack > 0.0:
        if mag <= slack:
            return 0.0, direction, slack - mag, triggered
        remaining = mag - slack
        return direction * remaining, direction, 0.0, triggered

    return delta, direction, 0.0, triggered


def _clamp(value: float, low: float, high: float) -> tuple[float, bool]:
    if value < low:
        return low, True
    if value > high:
        return high, True
    return value, False


def simulate_etch_sketch(
    commands: list[dict[str, float]],
    *,
    width: float = 400.0,
    height: float = 300.0,
    px_per_rad: float = 48.0,
    backlash_rad: float = 0.06,
    max_step_px: float = 1.5,
    shake_threshold: float = 13.0,
    shake_gain: float = 0.012,
    max_erase_per_step: float = 0.35,
    sample_limit: int = 200,
) -> dict[str, Any]:
    """Simulate two-dial motion, backlash, boundary clamping, and shake erase.

    For replay, start with `initial_sample` (before command zero), then
    apply `samples`. The origin does not consume the event budget. If
    `samples_truncated` is true, replay shows a prefix, not the final state.
    """
    w = _validate_positive("width", width)
    h = _validate_positive("height", height)
    ppr = _validate_positive("px_per_rad", px_per_rad)
    bl = _validate_nonnegative("backlash_rad", backlash_rad)
    step_px = _validate_positive("max_step_px", max_step_px)
    s_thresh = _validate_nonnegative("shake_threshold", shake_threshold)
    s_gain = _validate_nonnegative("shake_gain", shake_gain)
    s_max = _validate_positive("max_erase_per_step", max_erase_per_step)
    if s_max > 1.0:
        raise ValueError(f"max_erase_per_step must be <= 1.0, got {max_erase_per_step!r}")
    if not isinstance(sample_limit, int) or isinstance(sample_limit, bool) or sample_limit < 1:
        raise ValueError(f"sample_limit must be an int >= 1, got {sample_limit!r}")

    x = w / 2.0
    y = h / 2.0
    initial_sample = {
        "step": -1.0,
        "x": round(x, 6),
        "y": round(y, 6),
        "trace_visibility": 0.0,
        "erase_amount": 0.0,
    }
    dir_x = 0
    dir_y = 0
    slack_x = 0.0
    slack_y = 0.0

    total_path_length = 0.0
    total_substeps = 0
    clamped_steps = 0
    backlash_events = 0
    shake_erase_events = 0
    trace_visibility = 0.0

    samples: list[dict[str, float]] = []
    samples_truncated = False

    def _record_sample(step_idx: int, px: float, py: float, vis: float, erase: float) -> None:
        nonlocal samples_truncated
        if len(samples) < sample_limit:
            samples.append(
                {
                    "step": float(step_idx),
                    "x": round(px, 6),
                    "y": round(py, 6),
                    "trace_visibility": round(vis, 6),
                    "erase_amount": round(erase, 6),
                }
            )
        else:
            samples_truncated = True

    for idx, cmd in enumerate(commands):
        dx_rad = _validate_finite("dtheta_x", cmd.get("dtheta_x", 0.0))
        dy_rad = _validate_finite("dtheta_y", cmd.get("dtheta_y", 0.0))
        shake_delta = _validate_nonnegative("shake_delta", cmd.get("shake_delta", 0.0))

        eff_x, dir_x, slack_x, trig_x = _consume_backlash(dx_rad, dir_x, slack_x, bl)
        eff_y, dir_y, slack_y, trig_y = _consume_backlash(dy_rad, dir_y, slack_y, bl)
        if trig_x:
            backlash_events += 1
        if trig_y:
            backlash_events += 1

        target_x, clamped_x = _clamp(x + eff_x * ppr, 0.0, w)
        target_y, clamped_y = _clamp(y + eff_y * ppr, 0.0, h)
        if clamped_x or clamped_y:
            clamped_steps += 1

        dx_px = target_x - x
        dy_px = target_y - y
        dist = math.hypot(dx_px, dy_px)
        if dist > 0.0:
            substeps = max(1, math.ceil(dist / step_px))
            total_substeps += substeps
            total_path_length += dist
            trace_visibility = 1.0
            # Only the t=1 endpoint is recorded. Keep the logical substep
            # count without iterating over points that cannot be observed.
            _record_sample(idx, x + dx_px, y + dy_px, trace_visibility, 0.0)
        x = target_x
        y = target_y

        erase_amount = 0.0
        if shake_delta > s_thresh:
            erase_amount = min(s_max, (shake_delta - s_thresh) * s_gain)
            if erase_amount > 0.0:
                shake_erase_events += 1
                trace_visibility = max(0.0, trace_visibility * (1.0 - erase_amount))
                _record_sample(idx, x, y, trace_visibility, erase_amount)
        elif dist == 0.0:
            _record_sample(idx, x, y, trace_visibility, 0.0)

    return {
        "width": w,
        "height": h,
        "final_x": round(x, 6),
        "final_y": round(y, 6),
        "total_path_length": round(total_path_length, 6),
        "total_substeps": total_substeps,
        "clamped_steps": clamped_steps,
        "backlash_events": backlash_events,
        "shake_erase_events": shake_erase_events,
        "final_trace_visibility": round(trace_visibility, 6),
        "initial_sample": initial_sample,
        "samples": numbered_observations(samples),
        "samples_truncated": samples_truncated,
    }
