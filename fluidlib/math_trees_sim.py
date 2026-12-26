"""Simulation-based mathematical Christmas trees: Mandelbrot, Lorenz, Conway, Turing (stdlib).

Four of the "20 MATHEMATICAL CHRISTMAS TREES" from
https://x.com/Math_files/status/2136273723032268974 are iterative or
time-stepped simulations rather than closed formulas:

* MANDELBROT: ``z_{n+1} = z_n^2 + c`` with escape radius 2. Escape-time
  counts and the smooth (normalized) iteration count give a 3D relief
  grid over a bounding window; a triangular tree window keeps only the
  cells inside an isosceles tree silhouette.
* LORENZ: ``dx/dt = sigma (y - x)``, ``dy/dt = x (rho - z) - y``,
  ``dz/dt = x y - beta z`` with ``sigma = 10``, ``rho = 28``,
  ``beta = 8/3``, integrated with the shared 4th-order Runge-Kutta step.
  Up to 4,200 recorded points, with the trajectory bounding box and the
  number of wing switches (sign changes of ``x``).
* CONWAY: B3/S23 Game of Life on a square lattice restricted to a
  left-right symmetric triangular tree mask, recording live counts and
  whether mirror symmetry is preserved at every generation.
* TURING: Gray-Scott reaction-diffusion
  ``du/dt = D_u lap u - u v^2 + F (1 - u)``,
  ``dv/dt = D_v lap v + u v^2 - (F + k) v`` on a 2D lattice with the
  5-point Laplacian stencil, recording pattern variance and relief height.

Everything is deterministic (fixed seeds, no randomness) and keeps
discrete samples only; no animation is produced.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

SOURCE_URL = "https://x.com/Math_files/status/2136273723032268974"

MANDELBROT_ESCAPE_RADIUS = 2.0
DEFAULT_MANDELBROT_BOUNDS = (-2.5, 1.0, -1.25, 1.25)
MAX_GRID_SIDE = 256
MAX_ITERATIONS = 5000

LORENZ_SIGMA = 10.0
LORENZ_RHO = 28.0
LORENZ_BETA = 8.0 / 3.0
MAX_LORENZ_POINTS = 4200

GRAY_SCOTT_DU = 0.16
GRAY_SCOTT_DV = 0.08
GRAY_SCOTT_FEED = 0.035
GRAY_SCOTT_KILL = 0.065


def _bounded_int(value: Any, name: str, low: int, high: int) -> int:
    out = validate_nonnegative_int(value, name) if low <= 0 else validate_positive_int(value, name)
    if out < low or out > high:
        raise ValueError(f"{name} must be between {low} and {high}")
    return out


def _grid_side(value: Any, name: str, low: int = 2) -> int:
    return _bounded_int(value, name, low, MAX_GRID_SIDE)


def _flag(value: Any, name: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{name} must be a bool")
    return value


def _sample_rows(total: int, count: int) -> list[int]:
    if count == 0 or total == 0:
        return []
    if count >= total:
        return list(range(total))
    if count == 1:
        return [total - 1]
    return [round(i * (total - 1) / (count - 1)) for i in range(count)]


# --------------------------------------------------------------------------
# Tree window shared by the lattice simulations
# --------------------------------------------------------------------------

def tree_mask(rows: int, cols: int, *, trunk_rows: int | None = None) -> tuple[tuple[bool, ...], ...]:
    """Left-right symmetric triangular tree silhouette with a short trunk.

    In crown row ``r`` (the top ``rows - trunk_rows`` rows) a cell is inside
    when its distance from the centre line is within a reach that grows
    linearly with ``r``; the trunk is a narrow centred strip below.
    """
    rows = _grid_side(rows, "rows", 3)
    cols = _grid_side(cols, "cols", 3)
    trunk = max(1, rows // 6) if trunk_rows is None else _bounded_int(trunk_rows, "trunk_rows", 0, rows - 1)
    crown = rows - trunk
    centre = (cols - 1) / 2.0
    half = cols / 2.0
    trunk_half = max(0.5, cols / 10.0)
    mask = []
    for r in range(rows):
        if r < crown:
            reach = half * (r + 1) / crown
            mask.append(tuple(abs(c - centre) <= reach - 0.5 + 1e-12 for c in range(cols)))
        else:
            mask.append(tuple(abs(c - centre) <= trunk_half + 1e-12 for c in range(cols)))
    return tuple(mask)


def _full_mask(rows: int, cols: int) -> tuple[tuple[bool, ...], ...]:
    return tuple(tuple(True for _ in range(cols)) for _ in range(rows))


def is_mirror_symmetric(grid) -> bool:
    """True when every row equals its left-right mirror."""
    return all(tuple(row) == tuple(reversed(row)) for row in grid)


# --------------------------------------------------------------------------
# 1. MANDELBROT
# --------------------------------------------------------------------------

def mandelbrot_escape(c_real: float, c_imag: float, max_iter: int = 100) -> dict[str, Any]:
    """Escape-time and smooth iteration count of ``c = c_real + i c_imag``.

    Iterates ``z <- z^2 + c`` from ``z = 0`` and escapes once ``|z| > 2``.
    The smooth count is ``n + 1 - log2(log|z_n|)`` for escaped points and
    ``max_iter`` for points that never escape.
    """
    cr = validate_finite(c_real, "c_real")
    ci = validate_finite(c_imag, "c_imag")
    limit = _bounded_int(max_iter, "max_iter", 1, MAX_ITERATIONS)
    zr = zi = 0.0
    radius2 = MANDELBROT_ESCAPE_RADIUS ** 2
    for n in range(1, limit + 1):
        zr, zi = zr * zr - zi * zi + cr, 2.0 * zr * zi + ci
        mod2 = zr * zr + zi * zi
        if mod2 > radius2:
            smooth = n + 1.0 - math.log2(0.5 * math.log(mod2))
            return {"c": (cr, ci), "iterations": n, "escaped": True, "smooth": smooth,
                    "modulus": math.sqrt(mod2)}
    return {"c": (cr, ci), "iterations": limit, "escaped": False, "smooth": float(limit),
            "modulus": math.hypot(zr, zi)}


def _mandelbrot_bounds(re_min, re_max, im_min, im_max) -> tuple[float, float, float, float]:
    a = validate_finite(re_min, "re_min")
    b = validate_finite(re_max, "re_max")
    c = validate_finite(im_min, "im_min")
    d = validate_finite(im_max, "im_max")
    if not a < b:
        raise ValueError("re_min must be < re_max")
    if not c < d:
        raise ValueError("im_min must be < im_max")
    return a, b, c, d


def simulate_mandelbrot_tree(
    cols: int = 33,
    rows: int = 25,
    max_iter: int = 80,
    *,
    re_min: float = DEFAULT_MANDELBROT_BOUNDS[0],
    re_max: float = DEFAULT_MANDELBROT_BOUNDS[1],
    im_min: float = DEFAULT_MANDELBROT_BOUNDS[2],
    im_max: float = DEFAULT_MANDELBROT_BOUNDS[3],
    tree_window: bool = True,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Escape-time and smooth relief grid of the Mandelbrot set in a window.

    ``relief`` holds the smooth count (``max_iter`` inside the set); cells
    outside the triangular tree window are ``None`` when ``tree_window``.
    ``samples`` records one row per grid row: window cells, escaped cells
    and mean relief.
    """
    cols = _grid_side(cols, "cols")
    rows = _grid_side(rows, "rows")
    limit = _bounded_int(max_iter, "max_iter", 1, MAX_ITERATIONS)
    a, b, c, d = _mandelbrot_bounds(re_min, re_max, im_min, im_max)
    tree_window = _flag(tree_window, "tree_window")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mask = tree_mask(rows, cols) if tree_window else _full_mask(rows, cols)

    escape: list[tuple[int, ...]] = []
    relief: list[tuple[float | None, ...]] = []
    inside = escaped = 0
    max_relief = 0.0
    row_records = []
    for r in range(rows):
        # Top row is the largest imaginary part, as in the usual picture.
        im = d - (d - c) * r / (rows - 1)
        esc_row: list[int] = []
        rel_row: list[float | None] = []
        row_escaped = 0
        row_relief = 0.0
        row_cells = 0
        for k in range(cols):
            re = a + (b - a) * k / (cols - 1)
            point = mandelbrot_escape(re, im, limit)
            esc_row.append(point["iterations"])
            if not mask[r][k]:
                rel_row.append(None)
                continue
            rel_row.append(point["smooth"])
            row_cells += 1
            row_relief += point["smooth"]
            max_relief = max(max_relief, point["smooth"])
            if point["escaped"]:
                escaped += 1
                row_escaped += 1
            else:
                inside += 1
        escape.append(tuple(esc_row))
        relief.append(tuple(rel_row))
        row_records.append({
            "row": r,
            "im": im,
            "cells": row_cells,
            "escaped": row_escaped,
            "mean_relief": row_relief / row_cells if row_cells else 0.0,
        })

    samples = numbered_observations([row_records[i] for i in _sample_rows(rows, n_samples)])
    return {
        "bounds": {"re_min": a, "re_max": b, "im_min": c, "im_max": d},
        "cols": cols,
        "rows": rows,
        "max_iter": limit,
        "escape_radius": MANDELBROT_ESCAPE_RADIUS,
        "tree_window": tree_window,
        "mask": mask,
        "escape": tuple(escape),
        "relief": tuple(relief),
        "inside_count": inside,
        "escaped_count": escaped,
        "max_relief": max_relief,
        "samples": samples,
    }


# --------------------------------------------------------------------------
# 2. LORENZ
# --------------------------------------------------------------------------

def lorenz_derivative(
    x: float,
    y: float,
    z: float,
    *,
    sigma: float = LORENZ_SIGMA,
    rho: float = LORENZ_RHO,
    beta: float = LORENZ_BETA,
) -> tuple[float, float, float]:
    """``(sigma (y - x), x (rho - z) - y, x y - beta z)``."""
    x, y, z = validate_finite(x, "x"), validate_finite(y, "y"), validate_finite(z, "z")
    s = validate_finite(sigma, "sigma", positive=True)
    r = validate_finite(rho, "rho", positive=True)
    b = validate_finite(beta, "beta", positive=True)
    return s * (y - x), x * (r - z) - y, x * y - b * z


def count_wing_switches(xs) -> int:
    """Number of sign changes of ``x`` along a trajectory (zeros skipped)."""
    switches = 0
    previous = 0
    for value in xs:
        value = validate_finite(value, "x")
        sign = (value > 0.0) - (value < 0.0)
        if sign == 0:
            continue
        if previous != 0 and sign != previous:
            switches += 1
        previous = sign
    return switches


def simulate_lorenz_tree(
    points: int = MAX_LORENZ_POINTS,
    dt: float = 0.01,
    *,
    sigma: float = LORENZ_SIGMA,
    rho: float = LORENZ_RHO,
    beta: float = LORENZ_BETA,
    x0: float = 0.1,
    y0: float = 0.0,
    z0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """RK4 Lorenz trajectory with up to 4,200 points, bounding box and wing switches."""
    n_points = _bounded_int(points, "points", 1, MAX_LORENZ_POINTS)
    h = validate_finite(dt, "dt", positive=True)
    s = validate_finite(sigma, "sigma", positive=True)
    r = validate_finite(rho, "rho", positive=True)
    b = validate_finite(beta, "beta", positive=True)
    start = (validate_finite(x0, "x0"), validate_finite(y0, "y0"), validate_finite(z0, "z0"))
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    x, y, z = start

    def rhs(_t, state):
        sx, sy, sz = state
        return s * (sy - sx), sx * (r - sz) - sy, sx * sy - b * sz

    trajectory = [(0.0, x, y, z)]
    for step in range(1, n_points):
        x, y, z = rk4_step(rhs, (step - 1) * h, (x, y, z), h)
        if not all(math.isfinite(value) for value in (x, y, z)):
            raise ValueError("trajectory diverged; reduce dt")
        trajectory.append((step * h, x, y, z))

    xs = [p[1] for p in trajectory]
    ys = [p[2] for p in trajectory]
    zs = [p[3] for p in trajectory]
    samples = numbered_observations([
        {"time_s": trajectory[i][0], "x": trajectory[i][1], "y": trajectory[i][2], "z": trajectory[i][3],
         "wing": "right" if trajectory[i][1] > 0.0 else ("left" if trajectory[i][1] < 0.0 else "axis")}
        for i in _sample_rows(n_points, n_samples)
    ])
    equilibria: list[tuple[float, float, float]] = []
    if r > 1.0:
        root = math.sqrt(b * (r - 1.0))
        equilibria = [(-root, -root, r - 1.0), (root, root, r - 1.0)]
    return {
        "points": n_points,
        "dt": h,
        "sigma": s,
        "rho": r,
        "beta": b,
        "initial": start,
        "trajectory": tuple(trajectory),
        "bounding_box": {
            "x_min": min(xs), "x_max": max(xs),
            "y_min": min(ys), "y_max": max(ys),
            "z_min": min(zs), "z_max": max(zs),
        },
        "wing_switches": count_wing_switches(xs),
        "wing_equilibria": tuple(equilibria),
        "final": (x, y, z),
        "samples": samples,
    }


# --------------------------------------------------------------------------
# 3. CONWAY (B3/S23)
# --------------------------------------------------------------------------

def _validate_grid(grid, name: str = "grid") -> tuple[tuple[int, ...], ...]:
    if isinstance(grid, (str, bytes)) or not isinstance(grid, (list, tuple)) or not grid:
        raise ValueError(f"{name} must be a non-empty rectangular grid")
    width = None
    out = []
    for row in grid:
        if isinstance(row, (str, bytes)) or not isinstance(row, (list, tuple)) or not row:
            raise ValueError(f"{name} must be a non-empty rectangular grid")
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError(f"{name} must be rectangular")
        line = []
        for cell in row:
            if isinstance(cell, bool):
                line.append(int(cell))
            elif isinstance(cell, int) and cell in (0, 1):
                line.append(cell)
            else:
                raise ValueError(f"{name} cells must be 0 or 1")
        out.append(tuple(line))
    return tuple(out)


def _validate_mask(mask, rows: int, cols: int) -> tuple[tuple[bool, ...], ...]:
    if isinstance(mask, (str, bytes)) or not isinstance(mask, (list, tuple)) or len(mask) != rows:
        raise ValueError("mask must match the grid shape")
    out = []
    for row in mask:
        if isinstance(row, (str, bytes)) or not isinstance(row, (list, tuple)) or len(row) != cols:
            raise ValueError("mask must match the grid shape")
        if not all(isinstance(cell, bool) for cell in row):
            raise ValueError("mask cells must be bool")
        out.append(tuple(row))
    return tuple(out)


def life_step(grid, mask=None) -> tuple[tuple[int, ...], ...]:
    """One B3/S23 generation on a finite lattice (dead outside).

    Cells outside ``mask`` stay dead and are not counted as neighbours.
    """
    state = _validate_grid(grid)
    rows, cols = len(state), len(state[0])
    if mask is not None:
        mask = _validate_mask(mask, rows, cols)
    out = []
    for r in range(rows):
        line = []
        for c in range(cols):
            if mask is not None and not mask[r][c]:
                line.append(0)
                continue
            n = 0
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if dr == 0 and dc == 0:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < rows and 0 <= cc < cols and (mask is None or mask[rr][cc]):
                        n += state[rr][cc]
            alive = state[r][c]
            line.append(1 if (n == 3 or (alive and n == 2)) else 0)
        out.append(tuple(line))
    return tuple(out)


def default_life_seed(rows: int, cols: int) -> tuple[tuple[int, ...], ...]:
    """Symmetric seed: a centred vertical blinker in the crown plus a trunk column."""
    rows = _grid_side(rows, "rows", 3)
    cols = _grid_side(cols, "cols", 3)
    mask = tree_mask(rows, cols)
    grid = [[0] * cols for _ in range(rows)]
    mid = cols // 2
    trunk = max(1, rows // 6)
    crown_row = max(1, (rows - trunk) // 2)
    for dr in (-1, 0, 1):
        if 0 <= crown_row + dr < rows:
            grid[crown_row + dr][mid] = 1
    for r in range(rows - trunk, rows):
        grid[r][mid] = 1
    return tuple(tuple(v if mask[r][c] else 0 for c, v in enumerate(line)) for r, line in enumerate(grid))


def simulate_conway_tree(
    rows: int = 19,
    cols: int = 19,
    generations: int = 12,
    *,
    seed=None,
    tree_window: bool = True,
    sample_count: int = 0,
) -> dict[str, Any]:
    """B3/S23 evolution on a symmetric triangular tree lattice.

    Records the live count, births, deaths and mirror-symmetry flag of every
    generation (generation 0 is the seed).
    """
    rows = _grid_side(rows, "rows", 3)
    cols = _grid_side(cols, "cols", 3)
    gens = _bounded_int(generations, "generations", 0, 1000)
    tree_window = _flag(tree_window, "tree_window")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mask = tree_mask(rows, cols) if tree_window else _full_mask(rows, cols)
    if seed is None:
        grid = default_life_seed(rows, cols)
    else:
        grid = _validate_grid(seed, "seed")
        if len(grid) != rows or len(grid[0]) != cols:
            raise ValueError("seed must have shape rows x cols")
    grid = tuple(tuple(v if mask[r][c] else 0 for c, v in enumerate(line)) for r, line in enumerate(grid))

    def record(generation: int, state, previous) -> dict[str, Any]:
        births = deaths = 0
        if previous is not None:
            for r in range(rows):
                for c in range(cols):
                    if state[r][c] and not previous[r][c]:
                        births += 1
                    elif previous[r][c] and not state[r][c]:
                        deaths += 1
        return {
            "generation": generation,
            "live": sum(sum(line) for line in state),
            "births": births,
            "deaths": deaths,
            "symmetric": is_mirror_symmetric(state),
        }

    states = [grid]
    records = [record(0, grid, None)]
    for g in range(1, gens + 1):
        state = life_step(states[-1], mask)
        records.append(record(g, state, states[-1]))
        states.append(state)

    samples = numbered_observations([records[i] for i in _sample_rows(len(records), n_samples)])
    return {
        "rows": rows,
        "cols": cols,
        "generations": gens,
        "tree_window": tree_window,
        "mask": mask,
        "seed": states[0],
        "final": states[-1],
        "states": tuple(states),
        "live_counts": tuple(rec["live"] for rec in records),
        "symmetry_preserved": all(rec["symmetric"] for rec in records),
        "generation_records": tuple(records),
        "samples": samples,
    }


# --------------------------------------------------------------------------
# 4. TURING (Gray-Scott reaction-diffusion)
# --------------------------------------------------------------------------

def laplacian(field, r: int, c: int) -> float:
    """5-point Laplacian stencil with clamped (zero-flux) edges."""
    if isinstance(field, (str, bytes)) or not isinstance(field, (list, tuple)) or not field:
        raise ValueError("field must be a non-empty rectangular grid")
    rows = len(field)
    cols = len(field[0])
    r = validate_nonnegative_int(r, "r")
    c = validate_nonnegative_int(c, "c")
    if r >= rows or c >= cols:
        raise ValueError("cell index out of range")
    up = field[r - 1][c] if r > 0 else field[r][c]
    down = field[r + 1][c] if r < rows - 1 else field[r][c]
    left = field[r][c - 1] if c > 0 else field[r][c]
    right = field[r][c + 1] if c < cols - 1 else field[r][c]
    return up + down + left + right - 4.0 * field[r][c]


def gray_scott_step(
    u,
    v,
    *,
    du: float = GRAY_SCOTT_DU,
    dv: float = GRAY_SCOTT_DV,
    feed: float = GRAY_SCOTT_FEED,
    kill: float = GRAY_SCOTT_KILL,
    dt: float = 1.0,
):
    """One explicit Euler step of the Gray-Scott system."""
    du = validate_finite(du, "du", nonnegative=True)
    dv = validate_finite(dv, "dv", nonnegative=True)
    feed = validate_finite(feed, "feed", nonnegative=True)
    kill = validate_finite(kill, "kill", nonnegative=True)
    h = validate_finite(dt, "dt", positive=True)
    rows, cols = len(u), len(u[0])
    nu, nv = [], []
    for r in range(rows):
        lu, lv = [], []
        for c in range(cols):
            uvv = u[r][c] * v[r][c] * v[r][c]
            lu.append(u[r][c] + h * (du * laplacian(u, r, c) - uvv + feed * (1.0 - u[r][c])))
            lv.append(v[r][c] + h * (dv * laplacian(v, r, c) + uvv - (feed + kill) * v[r][c]))
        nu.append(tuple(lu))
        nv.append(tuple(lv))
    return tuple(nu), tuple(nv)


def _variance(values) -> float:
    values = list(values)
    if not values:
        return 0.0
    mean = sum(values) / len(values)
    return sum((x - mean) ** 2 for x in values) / len(values)


def simulate_turing_tree(
    rows: int = 25,
    cols: int = 25,
    steps: int = 400,
    *,
    du: float = GRAY_SCOTT_DU,
    dv: float = GRAY_SCOTT_DV,
    feed: float = GRAY_SCOTT_FEED,
    kill: float = GRAY_SCOTT_KILL,
    dt: float = 1.0,
    tree_window: bool = True,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Gray-Scott reaction-diffusion on a lattice, optionally clipped to a tree window.

    Initial state: ``u = 1``, ``v = 0`` with a centred symmetric square seed
    ``u = 0.5``, ``v = 0.25``. Records the ``v`` variance (pattern contrast)
    and relief height ``max v - min v`` at every step inside the window.
    """
    rows = _grid_side(rows, "rows", 3)
    cols = _grid_side(cols, "cols", 3)
    n_steps = _bounded_int(steps, "steps", 0, 20000)
    du = validate_finite(du, "du", nonnegative=True)
    dv = validate_finite(dv, "dv", nonnegative=True)
    feed = validate_finite(feed, "feed", nonnegative=True)
    kill = validate_finite(kill, "kill", nonnegative=True)
    h = validate_finite(dt, "dt", positive=True)
    if h * max(du, dv) > 0.25:
        raise ValueError("dt * max(du, dv) must be <= 0.25 for the explicit stencil")
    tree_window = _flag(tree_window, "tree_window")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mask = tree_mask(rows, cols) if tree_window else _full_mask(rows, cols)

    u = [[1.0] * cols for _ in range(rows)]
    v = [[0.0] * cols for _ in range(rows)]
    half_r, half_c = max(1, rows // 12), max(1, cols // 12)
    cr, cc = rows // 2, cols // 2
    for r in range(max(0, cr - half_r), min(rows, cr + half_r + 1)):
        for c in range(max(0, cc - half_c), min(cols, cc + half_c + 1)):
            u[r][c] = 0.5
            v[r][c] = 0.25
    u = tuple(tuple(line) for line in u)
    v = tuple(tuple(line) for line in v)

    def record(step: int) -> dict[str, Any]:
        vals = [v[r][c] for r in range(rows) for c in range(cols) if mask[r][c]]
        return {
            "time_s": step * h,
            "variance": _variance(vals),
            "relief_height": (max(vals) - min(vals)) if vals else 0.0,
            "mean_v": sum(vals) / len(vals) if vals else 0.0,
        }

    records = [record(0)]
    for step in range(1, n_steps + 1):
        u, v = gray_scott_step(u, v, du=du, dv=dv, feed=feed, kill=kill, dt=h)
        records.append(record(step))

    samples = numbered_observations([records[i] for i in _sample_rows(len(records), n_samples)])
    window_v = tuple(tuple(v[r][c] if mask[r][c] else None for c in range(cols)) for r in range(rows))
    rounded = tuple(tuple(round(x, 12) for x in line) for line in v)
    return {
        "rows": rows,
        "cols": cols,
        "steps": n_steps,
        "du": du,
        "dv": dv,
        "feed": feed,
        "kill": kill,
        "dt": h,
        "tree_window": tree_window,
        "mask": mask,
        "u": u,
        "v": v,
        "window_v": window_v,
        "initial_variance": records[0]["variance"],
        "final_variance": records[-1]["variance"],
        "final_relief_height": records[-1]["relief_height"],
        "symmetric": is_mirror_symmetric(rounded),
        "step_records": tuple(records),
        "samples": samples,
    }


def simulate_math_trees(sample_count: int = 0) -> dict[str, Any]:
    """Run the four simulation trees with their defaults."""
    n = validate_nonnegative_int(sample_count, "sample_count")
    return {
        "source": SOURCE_URL,
        "mandelbrot": simulate_mandelbrot_tree(sample_count=n),
        "lorenz": simulate_lorenz_tree(sample_count=n),
        "conway": simulate_conway_tree(sample_count=n),
        "turing": simulate_turing_tree(sample_count=n),
    }
