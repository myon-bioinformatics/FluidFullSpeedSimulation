"""3D linear-transformation animation samples for time-varying 3x3 matrices (stdlib, no animation).

A deterministic stylized bird polyhedron (or any 3D vertex cloud) is deformed
step by step by ``p' = M(t) p`` for the ten scenarios of the source video:

* ``yaw`` ``R_y(theta(t))``, ``roll`` ``R_x(theta(t))``, ``pitch`` ``R_z(theta(t))`` (``det = 1``)
* ``depth_shear`` ``[[1, 0, k(t)], [0, 1, 0], [0, 0, 1]]`` (``det = 1``)
* ``volume_fixed`` ``diag(s(t), 1/s(t)^2, s(t))`` (``det = 1``)
* ``uniform_scale`` ``diag(s(t), s(t), s(t))`` (``det = s(t)^3``)
* ``reflection_x`` ``diag(a(t), 1, 1)`` and ``reflection_y`` ``diag(1, a(t), 1)``,
  ``a`` crossing ``0`` from ``1`` to ``-1`` (orientation flip)
* ``onto_plane`` ``diag(1, 1, a(t))`` (rank 3 -> 2) and ``onto_line``
  ``diag(1, a(t), a(t))`` (rank 3 -> 1), ``a`` collapsing from ``1`` to ``0``

Every sample records ``det``, ``abs_det``, ``effective_rank``, ``orientation``
(``preserving`` / ``reversing`` / ``collapsed``), the transformed bounding box
``(dx, dy, dz)``, centroid, span and signed mesh volume, and is numbered on the
shared observation axis (``step``, and ``rate`` from ``t``). Source:
https://x.com/mathelirium/status/2136819445154603510. This module keeps discrete
samples and still geometry; it does not play the animation.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_positive_int

SOURCE_URL = "https://x.com/mathelirium/status/2136819445154603510"
DEFAULT_EPS = 1e-12
DEFAULT_SAMPLE_COUNT = 9
DEFAULT_DURATION = 1.0
ORIENTATIONS = ("preserving", "reversing", "collapsed")

Vector = tuple[float, float, float]
Matrix = tuple[Vector, Vector, Vector]

# Stylized bird, nose toward +x, up +y, wings along z. Closed, consistently
# oriented (outward) triangle mesh: a hexagonal body/head/tail ring with two
# wing tips.
BIRD_VERTEX_NAMES: tuple[str, ...] = (
    "beak", "crown", "tail_top", "tail_tip", "belly", "throat",
    "left_wing_tip", "right_wing_tip",
)
BIRD_VERTICES: tuple[Vector, ...] = (
    (1.6, 0.0, 0.0),
    (0.6, 0.45, 0.0),
    (-0.9, 0.35, 0.0),
    (-1.7, 0.1, 0.0),
    (-0.4, -0.45, 0.0),
    (0.8, -0.3, 0.0),
    (-0.2, 0.25, 1.5),
    (-0.2, 0.25, -1.5),
)
BIRD_FACES: tuple[tuple[int, int, int], ...] = (
    (0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6),
    (1, 0, 7), (2, 1, 7), (3, 2, 7), (4, 3, 7), (5, 4, 7), (0, 5, 7),
)

SCENARIO_ORDER: tuple[str, ...] = (
    "yaw", "roll", "pitch", "depth_shear", "volume_fixed",
    "uniform_scale", "reflection_x", "reflection_y", "onto_plane", "onto_line",
)

SCENARIOS: dict[str, dict[str, Any]] = {
    "yaw": {"label": "Yaw", "matrix": "R_y(theta(t))", "parameter": "theta", "family": "rotation"},
    "roll": {"label": "Roll", "matrix": "R_x(theta(t))", "parameter": "theta", "family": "rotation"},
    "pitch": {"label": "Pitch", "matrix": "R_z(theta(t))", "parameter": "theta", "family": "rotation"},
    "depth_shear": {"label": "Depth shear", "matrix": "[[1, 0, k(t)], [0, 1, 0], [0, 0, 1]]",
                    "parameter": "k", "family": "shear"},
    "volume_fixed": {"label": "Volume fixed", "matrix": "diag(s(t), 1/s(t)^2, s(t))",
                     "parameter": "s", "family": "scale"},
    "uniform_scale": {"label": "Uniform scale", "matrix": "diag(s(t), s(t), s(t))",
                      "parameter": "s", "family": "scale"},
    "reflection_x": {"label": "X-Reflection", "matrix": "diag(a(t), 1, 1)",
                     "parameter": "a", "family": "reflection"},
    "reflection_y": {"label": "Y-Reflection", "matrix": "diag(1, a(t), 1)",
                     "parameter": "a", "family": "reflection"},
    "onto_plane": {"label": "Onto a plane", "matrix": "diag(1, 1, a(t))",
                   "parameter": "a", "family": "projection"},
    "onto_line": {"label": "Onto a line", "matrix": "diag(1, a(t), a(t))",
                  "parameter": "a", "family": "projection"},
}

# Side-by-side pairs shown in the video.
GUIDE_PAIRS: tuple[tuple[str, str], ...] = (
    ("yaw", "roll"),
    ("pitch", "depth_shear"),
    ("volume_fixed", "uniform_scale"),
    ("reflection_x", "reflection_y"),
    ("onto_plane", "onto_line"),
)


# --- validation -----------------------------------------------------------

def _eps(eps: float) -> float:
    return validate_finite(eps, "eps", nonnegative=True)


def _vector(point: Sequence[float], name: str = "point") -> Vector:
    if isinstance(point, (str, bytes)):
        raise ValueError(f"{name} must be a 3D point")
    try:
        coords = tuple(point)
    except TypeError:
        raise ValueError(f"{name} must be a 3D point") from None
    if len(coords) != 3:
        raise ValueError(f"{name} must have exactly 3 coordinates")
    return (
        validate_finite(coords[0], f"{name}[0]"),
        validate_finite(coords[1], f"{name}[1]"),
        validate_finite(coords[2], f"{name}[2]"),
    )


def _matrix(matrix: Sequence[Sequence[float]], name: str = "matrix") -> Matrix:
    if isinstance(matrix, (str, bytes)):
        raise ValueError(f"{name} must be a 3x3 matrix")
    try:
        rows = tuple(matrix)
    except TypeError:
        raise ValueError(f"{name} must be a 3x3 matrix") from None
    if len(rows) != 3:
        raise ValueError(f"{name} must have exactly 3 rows")
    return tuple(_vector(row, f"{name}[{i}]") for i, row in enumerate(rows))  # type: ignore[return-value]


def _cloud(vertices: Iterable[Sequence[float]]) -> tuple[Vector, ...]:
    if isinstance(vertices, (str, bytes)):
        raise ValueError("vertices must be an iterable of 3D points")
    try:
        rows = tuple(vertices)
    except TypeError:
        raise ValueError("vertices must be an iterable of 3D points") from None
    if not rows:
        raise ValueError("vertices must contain at least one point")
    return tuple(_vector(row, f"vertices[{i}]") for i, row in enumerate(rows))


def _faces(
    faces: Iterable[Sequence[int]] | None, count: int
) -> tuple[tuple[int, int, int], ...] | None:
    if faces is None:
        return None
    checked = []
    for index, face in enumerate(faces):
        ids = tuple(face)
        if len(ids) != 3:
            raise ValueError(f"faces[{index}] must be a triangle of 3 vertex indices")
        for v in ids:
            if isinstance(v, bool) or not isinstance(v, int) or not 0 <= v < count:
                raise ValueError(f"faces[{index}] has an invalid vertex index")
        checked.append(ids)
    return tuple(checked)  # type: ignore[return-value]


def scenario_name(name: str) -> str:
    """Validate a scenario key."""
    if not isinstance(name, str) or name not in SCENARIOS:
        raise ValueError(f"unknown scenario {name!r}; expected one of {', '.join(SCENARIO_ORDER)}")
    return name


# --- linear algebra -------------------------------------------------------

def apply_matrix(matrix: Sequence[Sequence[float]], point: Sequence[float]) -> Vector:
    """``M p`` for a 3x3 matrix and a 3D point."""
    m = _matrix(matrix)
    x, y, z = _vector(point)
    return tuple(row[0] * x + row[1] * y + row[2] * z for row in m)  # type: ignore[return-value]


def transform_vertices(
    matrix: Sequence[Sequence[float]], vertices: Iterable[Sequence[float]]
) -> tuple[Vector, ...]:
    """Apply ``M`` to every vertex of a 3D cloud."""
    m = _matrix(matrix)
    return tuple(apply_matrix(m, p) for p in _cloud(vertices))


def matmul(a: Sequence[Sequence[float]], b: Sequence[Sequence[float]]) -> Matrix:
    """Product ``A B`` of two 3x3 matrices."""
    left, right = _matrix(a, "a"), _matrix(b, "b")
    return tuple(  # type: ignore[return-value]
        tuple(sum(left[i][k] * right[k][j] for k in range(3)) for j in range(3))
        for i in range(3)
    )


def determinant(matrix: Sequence[Sequence[float]]) -> float:
    """Determinant of a 3x3 matrix (cofactor expansion along the first row)."""
    (a, b, c), (d, e, f), (g, h, i) = _matrix(matrix)
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def _cross(u: Vector, v: Vector) -> Vector:
    return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])


def _norm(u: Vector) -> float:
    return math.sqrt(u[0] * u[0] + u[1] * u[1] + u[2] * u[2])


def effective_rank(matrix: Sequence[Sequence[float]], eps: float = DEFAULT_EPS) -> int:
    """Numerical rank from column norms and pairwise cross products.

    Rank 0 when every column is ~0; rank 1 when all columns are parallel;
    rank 2 when the columns are coplanar but not all parallel; otherwise 3.
    Thresholds are relative to the largest column norm.
    """
    m = _matrix(matrix)
    eps = _eps(eps)
    cols: tuple[Vector, ...] = tuple(  # type: ignore[assignment]
        tuple(m[r][c] for r in range(3)) for c in range(3)
    )
    scale = max(_norm(col) for col in cols)
    if scale <= eps:
        return 0
    area = max(_norm(_cross(cols[i], cols[j])) for i, j in ((0, 1), (0, 2), (1, 2)))
    if area <= eps * scale * scale:
        return 1
    if abs(determinant(m)) <= eps * scale ** 3:
        return 2
    return 3


def orientation(det: float, eps: float = DEFAULT_EPS) -> str:
    """``preserving`` / ``reversing`` / ``collapsed`` from the sign of ``det``."""
    det = validate_finite(det, "det")
    eps = _eps(eps)
    if abs(det) <= eps:
        return "collapsed"
    return "preserving" if det > 0.0 else "reversing"


def rotation_x(theta: float) -> Matrix:
    """Right-handed rotation about the x axis (roll)."""
    t = validate_finite(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((1.0, 0.0, 0.0), (0.0, c, -s), (0.0, s, c))


def rotation_y(theta: float) -> Matrix:
    """Right-handed rotation about the y axis (yaw)."""
    t = validate_finite(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((c, 0.0, s), (0.0, 1.0, 0.0), (-s, 0.0, c))


def rotation_z(theta: float) -> Matrix:
    """Right-handed rotation about the z axis (pitch)."""
    t = validate_finite(theta, "theta")
    c, s = math.cos(t), math.sin(t)
    return ((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0))


def diagonal(a: float, b: float, c: float) -> Matrix:
    """``diag(a, b, c)``."""
    return (
        (validate_finite(a, "a"), 0.0, 0.0),
        (0.0, validate_finite(b, "b"), 0.0),
        (0.0, 0.0, validate_finite(c, "c")),
    )


def depth_shear(k: float) -> Matrix:
    """``[[1, 0, k], [0, 1, 0], [0, 0, 1]]``: x shifts with depth z."""
    return ((1.0, 0.0, validate_finite(k, "k")), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


# --- schedules ------------------------------------------------------------

def scenario_parameter(name: str, progress: float) -> float:
    """Scenario parameter at normalized progress ``u`` in ``[0, 1]``.

    Rotations sweep ``theta`` from 0 to pi; depth shear sweeps ``k`` from 0 to 1;
    the scales sweep ``s`` from 1 to 2; reflections sweep ``a`` from 1 through 0
    to -1; projections sweep ``a`` from 1 down to 0.
    """
    name = scenario_name(name)
    u = validate_finite(progress, "progress")
    if not 0.0 <= u <= 1.0:
        raise ValueError("progress must be within [0, 1]")
    family = SCENARIOS[name]["family"]
    if family == "rotation":
        return math.pi * u
    if family == "shear":
        return u
    if family == "scale":
        return 1.0 + u
    if family == "reflection":
        return 1.0 - 2.0 * u
    return 1.0 - u


def scenario_matrix(name: str, progress: float) -> Matrix:
    """Matrix ``M(u)`` of a scenario at normalized progress ``u``."""
    p = scenario_parameter(name, progress)
    if name == "yaw":
        return rotation_y(p)
    if name == "roll":
        return rotation_x(p)
    if name == "pitch":
        return rotation_z(p)
    if name == "depth_shear":
        return depth_shear(p)
    if name == "volume_fixed":
        return diagonal(p, 1.0 / (p * p), p)
    if name == "uniform_scale":
        return diagonal(p, p, p)
    if name == "reflection_x":
        return diagonal(p, 1.0, 1.0)
    if name == "reflection_y":
        return diagonal(1.0, p, 1.0)
    if name == "onto_plane":
        return diagonal(1.0, 1.0, p)
    return diagonal(1.0, p, p)


def scenario_events(name: str) -> tuple[dict[str, Any], ...]:
    """Analytic progress values where the scenario becomes singular."""
    name = scenario_name(name)
    family = SCENARIOS[name]["family"]
    if family == "reflection":
        return ({"progress": 0.5, "kind": "orientation_flip", "rank_at_event": 2},)
    if name == "onto_plane":
        return ({"progress": 1.0, "kind": "rank_drop", "rank_at_event": 2},)
    if name == "onto_line":
        return ({"progress": 1.0, "kind": "rank_drop", "rank_at_event": 1},)
    return ()


# --- geometry -------------------------------------------------------------

def bird_mesh() -> dict[str, Any]:
    """The deterministic stylized bird polyhedron."""
    return {
        "name": "bird",
        "vertex_names": BIRD_VERTEX_NAMES,
        "vertices": BIRD_VERTICES,
        "faces": BIRD_FACES,
        "vertex_count": len(BIRD_VERTICES),
        "face_count": len(BIRD_FACES),
    }


def bounding_box(vertices: Iterable[Sequence[float]]) -> dict[str, Any]:
    """Axis-aligned bounds, extents ``(dx, dy, dz)``, centroid and diagonal span."""
    pts = _cloud(vertices)
    lo = tuple(min(p[i] for p in pts) for i in range(3))
    hi = tuple(max(p[i] for p in pts) for i in range(3))
    extents = tuple(hi[i] - lo[i] for i in range(3))
    centroid = tuple(sum(p[i] for p in pts) / len(pts) for i in range(3))
    return {
        "min": lo,
        "max": hi,
        "extents": extents,
        "centroid": centroid,
        "span": math.sqrt(sum(e * e for e in extents)),
    }


def signed_volume(
    vertices: Iterable[Sequence[float]], faces: Iterable[Sequence[int]]
) -> float:
    """Signed volume of a closed triangle mesh: ``sum dot(a, cross(b, c)) / 6``."""
    pts = _cloud(vertices)
    tris = _faces(faces, len(pts)) or ()
    total = 0.0
    for i, j, k in tris:
        a, b, c = pts[i], pts[j], pts[k]
        total += (
            a[0] * (b[1] * c[2] - b[2] * c[1])
            - a[1] * (b[0] * c[2] - b[2] * c[0])
            + a[2] * (b[0] * c[1] - b[1] * c[0])
        )
    return total / 6.0


_TELEMETRY = ("det", "effective_rank", "orientation", "bbox")


def frame_state(
    matrix: Sequence[Sequence[float]],
    vertices: Iterable[Sequence[float]] = BIRD_VERTICES,
    faces: Iterable[Sequence[int]] | None = BIRD_FACES,
    *,
    eps: float = DEFAULT_EPS,
) -> dict[str, Any]:
    """Transform a cloud by ``M`` and report determinant, rank, orientation and bounds."""
    m = _matrix(matrix)
    pts = _cloud(vertices)
    tris = _faces(faces, len(pts))
    eps = _eps(eps)
    det = determinant(m)
    image = tuple(apply_matrix(m, p) for p in pts)
    box = bounding_box(image)
    state: dict[str, Any] = {
        "matrix": m,
        "det": det,
        "abs_det": abs(det),
        "effective_rank": effective_rank(m, eps),
        "orientation": orientation(det, eps),
        "vertices": image,
        "bbox": box["extents"],
        "bbox_min": box["min"],
        "bbox_max": box["max"],
        "centroid": box["centroid"],
        "span": box["span"],
    }
    if tris is not None:
        state["signed_volume"] = signed_volume(image, tris)
    return state


# --- simulations ----------------------------------------------------------

def _sample_count(sample_count: int) -> int:
    count = validate_positive_int(sample_count, "sample_count")
    if count < 2:
        raise ValueError("sample_count must be at least 2")
    return count


def simulate_scenario(
    scenario: str = "yaw",
    *,
    sample_count: int = DEFAULT_SAMPLE_COUNT,
    duration: float = DEFAULT_DURATION,
    vertices: Iterable[Sequence[float]] | None = None,
    faces: Iterable[Sequence[int]] | None = None,
    eps: float = DEFAULT_EPS,
) -> dict[str, Any]:
    """Deform the bird (or a given cloud) step by step with one scenario's ``M(t)``."""
    name = scenario_name(scenario)
    count = _sample_count(sample_count)
    duration = validate_finite(duration, "duration", positive=True)
    eps = _eps(eps)
    if vertices is None:
        if faces is not None:
            raise ValueError("faces require explicit vertices")
        pts: tuple[Vector, ...] = BIRD_VERTICES
        tris: Any = BIRD_FACES
        mesh_name = "bird"
    else:
        pts = _cloud(vertices)
        tris = faces
        mesh_name = "custom"
    checked_faces = _faces(tris, len(pts))
    base_volume = signed_volume(pts, checked_faces) if checked_faces is not None else None
    samples: list[dict[str, Any]] = []
    for index in range(count):
        u = index / (count - 1)
        row: dict[str, Any] = {
            "t": duration * u,
            "progress": u,
            "parameter": scenario_parameter(name, u),
        }
        row.update(frame_state(scenario_matrix(name, u), pts, checked_faces, eps=eps))
        samples.append(row)
    samples = numbered_observations(samples)
    ranks = [row["effective_rank"] for row in samples]
    orientations = [row["orientation"] for row in samples]
    events = []
    for event in scenario_events(name):
        item = dict(event)
        item["t"] = duration * event["progress"]
        item["sampled"] = any(abs(row["progress"] - event["progress"]) <= 1e-12 for row in samples)
        events.append(item)
    result: dict[str, Any] = {
        "schema": "linear-transform-3d-scenario/v1",
        "source": SOURCE_URL,
        "scenario": name,
        "label": SCENARIOS[name]["label"],
        "matrix_formula": SCENARIOS[name]["matrix"],
        "parameter": SCENARIOS[name]["parameter"],
        "family": SCENARIOS[name]["family"],
        "mesh": mesh_name,
        "vertex_count": len(pts),
        "sample_count": count,
        "duration": duration,
        "eps": eps,
        "samples": samples,
        "events": events,
        "initial": {k: samples[0][k] for k in _TELEMETRY},
        "final": {k: samples[-1][k] for k in _TELEMETRY},
        "rank_initial": ranks[0],
        "rank_final": ranks[-1],
        "min_rank": min(ranks),
        "orientation_flipped": "reversing" in orientations,
        "collapsed_seen": "collapsed" in orientations,
        "det_preserved": all(abs(row["det"] - 1.0) <= 1e-9 for row in samples),
        "animation_played": False,
    }
    if base_volume is not None:
        result["base_signed_volume"] = base_volume
        result["volume_scales_with_det"] = all(
            abs(row["signed_volume"] - row["det"] * base_volume) <= 1e-9 * max(1.0, abs(base_volume))
            for row in samples
        )
    return result


def simulate_linear_transform_3d(
    *,
    sample_count: int = DEFAULT_SAMPLE_COUNT,
    duration: float = DEFAULT_DURATION,
    vertices: Iterable[Sequence[float]] | None = None,
    faces: Iterable[Sequence[int]] | None = None,
    eps: float = DEFAULT_EPS,
) -> dict[str, Any]:
    """Run all ten scenarios and summarize determinant, rank and orientation."""
    runs = {
        name: simulate_scenario(
            name, sample_count=sample_count, duration=duration,
            vertices=vertices, faces=faces, eps=eps,
        )
        for name in SCENARIO_ORDER
    }
    summary = []
    for name in SCENARIO_ORDER:
        run = runs[name]
        summary.append({
            "scenario": name,
            "label": run["label"],
            "matrix_formula": run["matrix_formula"],
            "det_initial": run["initial"]["det"],
            "det_final": run["final"]["det"],
            "rank_initial": run["rank_initial"],
            "rank_final": run["rank_final"],
            "orientation_initial": run["initial"]["orientation"],
            "orientation_final": run["final"]["orientation"],
            "orientation_flipped": run["orientation_flipped"],
            "det_preserved": run["det_preserved"],
        })
    return {
        "schema": "linear-transform-3d/v1",
        "source": SOURCE_URL,
        "scenario_order": SCENARIO_ORDER,
        "pairs": GUIDE_PAIRS,
        "scenarios": runs,
        "summary": summary,
        "animation_played": False,
    }


def scenario_spatial_record(result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still projections of one scenario's transformed vertices onto the x-y plane."""
    data = result if result is not None else simulate_scenario()
    rows = data["samples"]
    elements = []
    for row in (rows[0], rows[len(rows) // 2], rows[-1]):
        elements.append({
            "type": "polyline",
            "name": "step " + str(row["step"]),
            "points": [(p[0], p[1]) for p in row["vertices"]],
        })
    return {
        "title": "3D linear transform: " + str(data["label"]),
        "x_title": "x",
        "y_title": "y",
        "elements": elements,
    }
