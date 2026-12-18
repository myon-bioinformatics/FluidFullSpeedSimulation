"""Independent Tetris-piece free-fall closed-form reference (stdlib only).

Piece centre under constant g: y(t)=y0+v0 t+½ g t² until lock height.
Discrete board / line-clear belongs in FFSS; tetromino C4 math in Aoi.
Canonical owner: SciSeqInfSuites ``ssislib/tetris_piece_gravity_reference.py``
(vendored with local ``_finite``).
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


DEFAULT_G_CELL_S2 = 20.0  # teaching soft-drop scale (cells / s²)


def free_fall_y(
    t_s: float,
    *,
    y0_cell: float = 20.0,
    v0_cell_s: float = 0.0,
    g_cell_s2: float = DEFAULT_G_CELL_S2,
) -> dict[str, float]:
    """Return y(t) = y0 + v0 t + ½ g t² (positive y up; g positive downward ⇒ −½)."""
    t = _finite(t_s, "t_s", nonnegative=True)
    y0 = _finite(y0_cell, "y0_cell")
    v0 = _finite(v0_cell_s, "v0_cell_s")
    g = _finite(g_cell_s2, "g_cell_s2", positive=True)
    # Screen/board: larger row index is lower; treat +g as increasing row.
    y = y0 + v0 * t + 0.5 * g * t * t
    v = v0 + g * t
    return {"t_s": t, "y_cell": y, "v_cell_s": v, "g_cell_s2": g}


def time_to_lock(
    *,
    y0_cell: float = 20.0,
    lock_y_cell: float = 0.0,
    v0_cell_s: float = 0.0,
    g_cell_s2: float = DEFAULT_G_CELL_S2,
) -> dict[str, float]:
    """Solve for first t≥0 with y(t) ≥ lock_y when falling downward (+g, +y down)."""
    y0 = _finite(y0_cell, "y0_cell")
    y_lock = _finite(lock_y_cell, "lock_y_cell")
    v0 = _finite(v0_cell_s, "v0_cell_s")
    g = _finite(g_cell_s2, "g_cell_s2", positive=True)
    # y0 + v0 t + ½ g t² = y_lock  ⇒  ½ g t² + v0 t + (y0−y_lock) = 0
    # With +y down: lock when y reaches larger lock_y from smaller y0.
    dy = y_lock - y0
    if dy < 0.0:
        raise ValueError("lock_y_cell must be >= y0_cell for downward fall")
    if dy == 0.0:
        return {
            "t_lock_s": 0.0,
            "v_lock_cell_s": v0,
            "y0_cell": y0,
            "lock_y_cell": y_lock,
            "post_lock_v_cell_s": 0.0,
        }
    # ½ g t² + v0 t − dy = 0
    a = 0.5 * g
    b = v0
    c = -dy
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        raise ValueError("no real lock time")
    sqrt_d = math.sqrt(disc)
    t1 = (-b + sqrt_d) / (2.0 * a)
    t2 = (-b - sqrt_d) / (2.0 * a)
    candidates = [t for t in (t1, t2) if t >= 0.0]
    if not candidates:
        raise ValueError("no nonnegative lock time")
    t_lock = min(candidates)
    v_lock = v0 + g * t_lock
    return {
        "t_lock_s": t_lock,
        "v_lock_cell_s": v_lock,
        "y0_cell": y0,
        "lock_y_cell": y_lock,
        "post_lock_v_cell_s": 0.0,  # inelastic lock
    }
