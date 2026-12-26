"""2D Jacobian area-folding samples for ``f(x, y) = (x² + y, x y)`` (stdlib, no animation).

The analytic Jacobian is ``J = [[2x, 1], [y, x]]`` with ``det J = 2x² − y``.
A small square around ``(x, y)`` maps to a parallelogram spanned by the
tangent vectors ``e_x = (2x, y)`` (red) and ``e_y = (1, x)`` (blue); its
area scales by ``|det J|``. Orientation is preserved where ``det J > 0``,
collapsed where ``det J = 0`` and reversed where ``det J < 0``. The fold
curve ``y = 2x²`` maps to the envelope ``(u, v) = (3x², 2x³)``, which
satisfies ``4u³ = 27v²``.

The closed loop visits the source video's key points
``(1, 1) → (1.5, 1) → (1, 2) → (0.5, 3) → (√0.5, 1) → (1, 1)`` along
straight legs, records every sample and locates each fold crossing
exactly (``det J`` is quadratic along a straight leg). The grid
deformation maps ``[1, 2] × [1, 2]``: constant-``y`` lines become
parabolas and constant-``x`` lines stay straight. Source:
https://x.com/matheorems/status/2136165015539593306 ("The Jacobian can
crush a square"). This module keeps discrete samples and still geometry;
it does not play the animation.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_positive_int

SOURCE_URL = "https://x.com/matheorems/status/2136165015539593306"
DEFAULT_EPS = 1e-12
DEFAULT_PARALLELOGRAM_STEP = 0.1
DEFAULT_STEPS_PER_LEG = 8
DEFAULT_GRID_LINES = 5
DEFAULT_GRID_SAMPLES = 21
DEFAULT_MESH = 20
ORIENTATIONS = ("preserved", "singular", "flipped")

# Key points of the closed loop, in video order: (label, x, y).
LOOP_WAYPOINTS: tuple[tuple[str, float, float], ...] = (
    ("start", 1.0, 1.0),
    ("stretch", 1.5, 1.0),
    ("first_fold", 1.0, 2.0),
    ("flipped", 0.5, 3.0),
    ("second_fold", math.sqrt(0.5), 1.0),
    ("return", 1.0, 1.0),
)


def _point(x: float, y: float) -> tuple[float, float]:
    return validate_finite(x, "x"), validate_finite(y, "y")


def _eps(eps: float) -> float:
    return validate_finite(eps, "eps", nonnegative=True)


def fold_map(x: float, y: float) -> tuple[float, float]:
    """``f(x, y) = (x² + y, x y)``."""
    x, y = _point(x, y)
    return x * x + y, x * y


def jacobian(x: float, y: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """Analytic Jacobian ``[[2x, 1], [y, x]]``."""
    x, y = _point(x, y)
    return ((2.0 * x, 1.0), (y, x))


def jacobian_determinant(x: float, y: float) -> float:
    """``det J = 2x² − y``."""
    x, y = _point(x, y)
    return 2.0 * x * x - y


def orientation(det_j: float, eps: float = DEFAULT_EPS) -> str:
    """``preserved`` / ``singular`` / ``flipped`` from the sign of ``det J``."""
    det_j = validate_finite(det_j, "det_j")
    eps = _eps(eps)
    if abs(det_j) <= eps:
        return "singular"
    return "preserved" if det_j > 0.0 else "flipped"


def tangent_basis(x: float, y: float) -> dict[str, Any]:
    """Columns of ``J``: ``e_x = (2x, y)`` (red) and ``e_y = (1, x)`` (blue)."""
    (a, b), (c, d) = jacobian(x, y)
    return {"e_x": (a, c), "e_y": (b, d), "e_x_color": "red", "e_y_color": "blue"}


def parallelogram(x: float, y: float, step: float = DEFAULT_PARALLELOGRAM_STEP) -> dict[str, Any]:
    """Image parallelogram of the square ``[x, x+h] × [y, y+h]`` under the linearization."""
    h = validate_finite(step, "step", positive=True)
    u, v = fold_map(x, y)
    basis = tangent_basis(x, y)
    ex, ey = basis["e_x"], basis["e_y"]
    vertices = (
        (u, v),
        (u + h * ex[0], v + h * ex[1]),
        (u + h * (ex[0] + ey[0]), v + h * (ex[1] + ey[1])),
        (u + h * ey[0], v + h * ey[1]),
    )
    signed = h * h * jacobian_determinant(x, y)
    return {
        "step": h,
        "origin": (u, v),
        "e_x": ex,
        "e_y": ey,
        "vertices": vertices,
        "signed_area": signed,
        "area": abs(signed),
    }


def local_state(
    x: float,
    y: float,
    *,
    eps: float = DEFAULT_EPS,
    step: float = DEFAULT_PARALLELOGRAM_STEP,
) -> dict[str, Any]:
    """Jacobian, determinant, area scale, orientation and parallelogram at ``(x, y)``."""
    u, v = fold_map(x, y)
    det_j = jacobian_determinant(x, y)
    return {
        "x": float(x),
        "y": float(y),
        "u": u,
        "v": v,
        "J": jacobian(x, y),
        "det_j": det_j,
        "area_scale": abs(det_j),
        "orientation": orientation(det_j, eps),
        "basis": tangent_basis(x, y),
        "parallelogram": parallelogram(x, y, step),
    }


def fold_curve_point(x: float) -> tuple[float, float]:
    """Point ``(x, 2x²)`` on the fold curve ``y = 2x²``."""
    x = validate_finite(x, "x")
    return x, 2.0 * x * x


def fold_image_point(x: float) -> tuple[float, float]:
    """Image ``(3x², 2x³)`` of the fold point ``(x, 2x²)``."""
    x = validate_finite(x, "x")
    return 3.0 * x * x, 2.0 * x * x * x


def envelope_residual(u: float, v: float) -> float:
    """``4u³ − 27v²``; zero on the fold envelope."""
    u, v = _point(u, v)
    return 4.0 * u ** 3 - 27.0 * v * v


def _quadratic_roots(a: float, b: float, c: float) -> list[float]:
    if a == 0.0:
        if b == 0.0:
            return []
        return [-c / b]
    disc = b * b - 4.0 * a * c
    if disc < 0.0:
        # A tangency can turn slightly negative by rounding; keep it as a double root.
        if disc > -1e-15 * max(1.0, b * b, abs(4.0 * a * c)):
            disc = 0.0
        else:
            return []
    root = math.sqrt(disc)
    if root == 0.0:
        return [-b / (2.0 * a)]
    # Stable form avoids cancellation.
    q = -0.5 * (b + math.copysign(root, b)) if b != 0.0 else -0.5 * root
    roots = [q / a, c / q]
    return sorted(roots)


def leg_fold_crossings(
    start: tuple[float, float], end: tuple[float, float]
) -> list[dict[str, Any]]:
    """Exact parameters ``s ∈ [0, 1]`` where the straight leg meets ``det J = 0``.

    Along ``(x, y) = start + s (end − start)``, ``det J = 2x² − y`` is the
    quadratic ``2 dx² s² + (4 x0 dx − dy) s + (2 x0² − y0)``. A leg lying on
    the fold is reported once at its start with ``along_fold`` true.
    """
    x0, y0 = _point(*start)
    x1, y1 = _point(*end)
    dx, dy = x1 - x0, y1 - y0
    a = 2.0 * dx * dx
    b = 4.0 * x0 * dx - dy
    c = 2.0 * x0 * x0 - y0
    if a == 0.0 and b == 0.0 and c == 0.0:
        return [{"s": 0.0, "x": x0, "y": y0, "along_fold": True}]
    hits: list[dict[str, Any]] = []
    for s in _quadratic_roots(a, b, c):
        if -1e-12 <= s <= 1.0 + 1e-12:
            s = min(1.0, max(0.0, s))
            if hits and abs(hits[-1]["s"] - s) <= 1e-12:
                continue
            hits.append({"s": s, "x": x0 + s * dx, "y": y0 + s * dy, "along_fold": False})
    return hits


def _waypoints(waypoints: Any) -> tuple[tuple[str, float, float], ...]:
    rows = tuple(waypoints)
    if len(rows) < 2:
        raise ValueError("waypoints must contain at least two points")
    checked = []
    for index, row in enumerate(rows):
        if len(row) == 2:
            label, (x, y) = f"p{index}", row
        elif len(row) == 3:
            label, x, y = row
        else:
            raise ValueError("each waypoint must be (x, y) or (label, x, y)")
        x, y = _point(x, y)
        checked.append((str(label), x, y))
    return tuple(checked)


def simulate_closed_loop(
    *,
    waypoints: Any = LOOP_WAYPOINTS,
    steps_per_leg: int = DEFAULT_STEPS_PER_LEG,
    eps: float = DEFAULT_EPS,
    step: float = DEFAULT_PARALLELOGRAM_STEP,
) -> dict[str, Any]:
    """Sample the closed loop and detect every fold crossing exactly."""
    points = _waypoints(waypoints)
    per_leg = validate_positive_int(steps_per_leg, "steps_per_leg")
    eps = _eps(eps)
    legs = len(points) - 1
    samples: list[dict[str, Any]] = []
    events: list[dict[str, Any]] = []
    for leg in range(legs):
        label0, x0, y0 = points[leg]
        label1, x1, y1 = points[leg + 1]
        for hit in leg_fold_crossings((x0, y0), (x1, y1)):
            # A crossing at s = 0 is the previous leg's end; keep it once.
            if leg > 0 and hit["s"] == 0.0 and not hit["along_fold"]:
                continue
            state = local_state(hit["x"], hit["y"], eps=eps, step=step)
            events.append({
                "leg": leg,
                "from": label0,
                "to": label1,
                "s": hit["s"],
                "t": (leg + hit["s"]) / legs,
                "x": hit["x"],
                "y": hit["y"],
                "u": state["u"],
                "v": state["v"],
                "det_j": state["det_j"],
                "envelope_residual": envelope_residual(state["u"], state["v"]),
                "along_fold": hit["along_fold"],
                "waypoint": label0 if hit["s"] == 0.0 else (label1 if hit["s"] == 1.0 else None),
            })
        last = per_leg if leg == legs - 1 else per_leg - 1
        for k in range(last + 1):
            s = k / per_leg
            x = x0 + s * (x1 - x0)
            y = y0 + s * (y1 - y0)
            row: dict[str, Any] = {"t": (leg + s) / legs, "leg": leg}
            row.update(local_state(x, y, eps=eps, step=step))
            row["waypoint"] = label0 if k == 0 else (label1 if k == per_leg else None)
            samples.append(row)
    keypoints = []
    for index, (label, x, y) in enumerate(points):
        row = {"label": label, "t": index / legs}
        row.update(local_state(x, y, eps=eps, step=step))
        keypoints.append(row)
    # Number the walk on the shared observation axis (step, and rate from t).
    samples = numbered_observations(samples)
    counts = {name: sum(1 for row in samples if row["orientation"] == name) for name in ORIENTATIONS}
    return {
        "schema": "jacobian-fold-loop/v1",
        "source": SOURCE_URL,
        "map": "f(x, y) = (x^2 + y, x*y)",
        "steps_per_leg": per_leg,
        "eps": eps,
        "legs": legs,
        "closed": points[0][1:] == points[-1][1:],
        "keypoints": keypoints,
        "samples": samples,
        "fold_crossings": events,
        "fold_crossing_count": len(events),
        "orientation_counts": counts,
        "orientation_reversed": counts["flipped"] > 0,
        "animation_played": False,
    }


def _linspace(lo: float, hi: float, count: int) -> list[float]:
    if count == 1:
        return [lo]
    return [lo + (hi - lo) * i / (count - 1) for i in range(count)]


def _bounds(
    x_min: float, x_max: float, y_min: float, y_max: float
) -> tuple[float, float, float, float]:
    x_min = validate_finite(x_min, "x_min")
    x_max = validate_finite(x_max, "x_max")
    y_min = validate_finite(y_min, "y_min")
    y_max = validate_finite(y_max, "y_max")
    if not x_min < x_max:
        raise ValueError("x_min must be < x_max")
    if not y_min < y_max:
        raise ValueError("y_min must be < y_max")
    return x_min, x_max, y_min, y_max


def horizontal_image_is_parabola(
    y: float, points: list[tuple[float, float]], tol: float = 1e-9
) -> bool:
    """Constant-``y`` image satisfies ``u = (v / y)² + y`` when ``y ≠ 0``."""
    if y == 0.0:
        return all(abs(v) <= tol for _u, v in points)
    return all(abs(u - ((v / y) ** 2 + y)) <= tol * max(1.0, abs(u)) for u, v in points)


def vertical_image_is_line(
    x: float, points: list[tuple[float, float]], tol: float = 1e-9
) -> bool:
    """Constant-``x`` image satisfies ``u = x² + v / x`` when ``x ≠ 0``."""
    if x == 0.0:
        return all(abs(v) <= tol for _u, v in points)
    return all(abs(u - (x * x + v / x)) <= tol * max(1.0, abs(u)) for u, v in points)


def simulate_grid_deformation(
    *,
    x_min: float = 1.0,
    x_max: float = 2.0,
    y_min: float = 1.0,
    y_max: float = 2.0,
    lines: int = DEFAULT_GRID_LINES,
    samples_per_line: int = DEFAULT_GRID_SAMPLES,
    mesh: int = DEFAULT_MESH,
    eps: float = DEFAULT_EPS,
) -> dict[str, Any]:
    """Map a rectangular grid and summarize the orientation of its mesh cells."""
    x_min, x_max, y_min, y_max = _bounds(x_min, x_max, y_min, y_max)
    lines = validate_positive_int(lines, "lines")
    samples_per_line = validate_positive_int(samples_per_line, "samples_per_line")
    mesh = validate_positive_int(mesh, "mesh")
    if lines < 2 or samples_per_line < 2:
        raise ValueError("lines and samples_per_line must be at least 2")
    eps = _eps(eps)
    xs = _linspace(x_min, x_max, samples_per_line)
    ys = _linspace(y_min, y_max, samples_per_line)
    horizontal = []
    for y in _linspace(y_min, y_max, lines):
        image = [fold_map(x, y) for x in xs]
        horizontal.append({
            "y": y,
            "domain": [(x, y) for x in xs],
            "image": image,
            "image_is_parabola": horizontal_image_is_parabola(y, image),
        })
    vertical = []
    for x in _linspace(x_min, x_max, lines):
        image = [fold_map(x, y) for y in ys]
        vertical.append({
            "x": x,
            "domain": [(x, y) for y in ys],
            "image": image,
            "image_is_line": vertical_image_is_line(x, image),
        })
    corner_names = (
        ("lower_left", x_min, y_min),
        ("lower_right", x_max, y_min),
        ("upper_left", x_min, y_max),
        ("upper_right", x_max, y_max),
    )
    anchors = {}
    for name, x, y in corner_names:
        state = local_state(x, y, eps=eps)
        anchors[name] = {
            "domain": (x, y),
            "image": (state["u"], state["v"]),
            "det_j": state["det_j"],
            "orientation": state["orientation"],
        }
    counts = {name: 0 for name in ORIENTATIONS}
    dx = (x_max - x_min) / mesh
    dy = (y_max - y_min) / mesh
    for i in range(mesh):
        cx = x_min + (i + 0.5) * dx
        for j in range(mesh):
            cy = y_min + (j + 0.5) * dy
            counts[orientation(jacobian_determinant(cx, cy), eps)] += 1
    return {
        "schema": "jacobian-fold-grid/v1",
        "source": SOURCE_URL,
        "bounds": {"x_min": x_min, "x_max": x_max, "y_min": y_min, "y_max": y_max},
        "lines": lines,
        "samples_per_line": samples_per_line,
        "mesh": mesh,
        "horizontal_curves": horizontal,
        "vertical_lines": vertical,
        "anchors": anchors,
        "cell_counts": counts,
        "cell_total": mesh * mesh,
        "all_horizontal_parabolas": all(row["image_is_parabola"] for row in horizontal),
        "all_vertical_lines": all(row["image_is_line"] for row in vertical),
        "animation_played": False,
    }


def loop_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still polylines of the loop and the fold in the domain, and their images."""
    data = res if res is not None else simulate_closed_loop()
    domain = [(row["x"], row["y"]) for row in data["samples"]]
    image = [(row["u"], row["v"]) for row in data["samples"]]
    fold = [fold_curve_point(-1.5 + 3.0 * i / 60) for i in range(61)]
    envelope = [fold_image_point(-1.5 + 3.0 * i / 60) for i in range(61)]
    return {
        "title": "ヤコビアンの折り畳み（閉ループ）",
        "x_title": "x, u",
        "y_title": "y, v",
        "anchors": {row["label"]: (row["x"], row["y"]) for row in data["keypoints"]},
        "elements": [
            {"type": "polyline", "name": "loop", "points": domain},
            {"type": "polyline", "name": "fold y = 2x²", "points": fold},
            {"type": "polyline", "name": "image", "points": image},
            {"type": "polyline", "name": "envelope 4u³ = 27v²", "points": envelope},
        ],
    }
