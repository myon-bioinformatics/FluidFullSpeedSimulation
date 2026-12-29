"""Thin Tetris-style free-fall closed form for a piece center (stdlib only).

y(t) = y0 + v0 t + ½ g t² until lock height. Discrete board / line-clear
belongs in FluidFullSpeedSimulation; tetromino C₄ geometry belongs in Aoi.
"""

from __future__ import annotations

from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.math_primitives import quadratic_largest_nonneg_root
from ssislib.vacuum_validation import _finite

# Screen-style defaults: +y downward, g > 0, lock on a lower shelf.
DEFAULT_Y0_M = 0.0
DEFAULT_V0_MPS = 0.0
DEFAULT_LOCK_HEIGHT_M = 20.0


def time_to_lock(
    *,
    y0_m: float = DEFAULT_Y0_M,
    v0_mps: float = DEFAULT_V0_MPS,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
    lock_height_m: float = DEFAULT_LOCK_HEIGHT_M,
) -> dict[str, float]:
    """Return the first t ≥ 0 with y(t) = lock_height under y = y0 + v0 t + ½ g t².

    Requires g > 0 and lock_height ≥ y0 when starting at rest or moving toward
    the lock (+v0 when +y is toward the lock). Already at/past lock → t = 0.
    """
    y0 = _finite(y0_m, "y0_m")
    v0 = _finite(v0_mps, "v0_mps")
    g = _finite(g_mps2, "g_mps2", positive=True)
    y_lock = _finite(lock_height_m, "lock_height_m")
    dy = y0 - y_lock
    if dy >= 0.0:
        # At or past lock height (downward-positive convention).
        return {
            "time_to_lock_s": 0.0,
            "y0_m": y0,
            "v0_mps": v0,
            "g_mps2": g,
            "lock_height_m": y_lock,
            "already_locked": 1.0,
        }
    # ½ g t² + v0 t + (y0 - y_lock) = 0 with (y0 - y_lock) < 0.
    t_lock = quadratic_largest_nonneg_root(0.5 * g, v0, dy)
    return {
        "time_to_lock_s": t_lock,
        "y0_m": y0,
        "v0_mps": v0,
        "g_mps2": g,
        "lock_height_m": y_lock,
        "already_locked": 0.0,
    }


def velocity_at_lock(
    *,
    y0_m: float = DEFAULT_Y0_M,
    v0_mps: float = DEFAULT_V0_MPS,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
    lock_height_m: float = DEFAULT_LOCK_HEIGHT_M,
) -> dict[str, float]:
    """Return free-fall velocity vy = v0 + g t_lock at the lock instant."""
    timing = time_to_lock(
        y0_m=y0_m,
        v0_mps=v0_mps,
        g_mps2=g_mps2,
        lock_height_m=lock_height_m,
    )
    t_lock = timing["time_to_lock_s"]
    v0 = timing["v0_mps"]
    g = timing["g_mps2"]
    vy = v0 + g * t_lock
    return {
        "velocity_at_lock_mps": vy,
        "time_to_lock_s": t_lock,
        "y0_m": timing["y0_m"],
        "lock_height_m": timing["lock_height_m"],
        "g_mps2": g,
    }


def free_fall_center(
    t_s: float,
    *,
    y0_m: float = DEFAULT_Y0_M,
    v0_mps: float = DEFAULT_V0_MPS,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
    lock_height_m: float = DEFAULT_LOCK_HEIGHT_M,
    inelastic_lock: bool = True,
) -> dict[str, float]:
    """Return piece-center y(t) and vy(t), clamping at lock height.

    Pre-lock: y = y0 + v0 t + ½ g t², vy = v0 + g t.
    At/after lock: y = lock_height; if ``inelastic_lock`` then vy = 0,
    otherwise vy stays at the free-fall lock impact speed.
    """
    t = _finite(t_s, "t_s", nonnegative=True)
    if type(inelastic_lock) is not bool:
        raise ValueError("inelastic_lock must be a bool")
    timing = time_to_lock(
        y0_m=y0_m,
        v0_mps=v0_mps,
        g_mps2=g_mps2,
        lock_height_m=lock_height_m,
    )
    y0 = timing["y0_m"]
    v0 = timing["v0_mps"]
    g = timing["g_mps2"]
    y_lock = timing["lock_height_m"]
    t_lock = timing["time_to_lock_s"]
    if t >= t_lock:
        impact = velocity_at_lock(
            y0_m=y0,
            v0_mps=v0,
            g_mps2=g,
            lock_height_m=y_lock,
        )["velocity_at_lock_mps"]
        vy = 0.0 if inelastic_lock else impact
        return {
            "t_s": t,
            "y_m": y_lock,
            "vy_mps": vy,
            "locked": 1.0,
            "time_to_lock_s": t_lock,
            "inelastic_lock": float(inelastic_lock),
            "impact_speed_mps": impact,
        }
    y = y0 + v0 * t + 0.5 * g * t * t
    vy = v0 + g * t
    return {
        "t_s": t,
        "y_m": y,
        "vy_mps": vy,
        "locked": 0.0,
        "time_to_lock_s": t_lock,
        "inelastic_lock": float(inelastic_lock),
        "impact_speed_mps": v0 + g * t_lock,
    }
