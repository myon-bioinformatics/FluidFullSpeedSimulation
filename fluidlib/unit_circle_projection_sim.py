"""Discrete unit-circle → sin/cos projection acceptance (stdlib; no animation).

Samples θ on the unit circle and accepts:
  - cos²θ + sin²θ = 1
  - independent series: x(θ)=cosθ, y(θ)=sinθ
  - helix (cosθ, sinθ, θ) projects to those series

3D timeline figure JSON follows the Plotly schema so MAKIMONO's registered
``plotly`` browser module can render it; this module does not embed Three.js
or a custom WebGL timeline.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

TWO_PI = 2.0 * math.pi
DEFAULT_SAMPLES = 128
DEFAULT_TURNS = 2.0


def _theta_grid(samples: int, *, turns: float = DEFAULT_TURNS) -> list[float]:
    n = validate_positive_int(samples, "samples")
    if n < 8:
        raise ValueError("samples must be >= 8")
    t = validate_finite(turns, "turns", positive=True)
    # Inclusive end so the last sample closes one full turn lattice.
    return [TWO_PI * t * (k / (n - 1)) for k in range(n)]


def sample_projections(
    samples: int = DEFAULT_SAMPLES,
    *,
    turns: float = DEFAULT_TURNS,
    radius: float = 1.0,
) -> dict[str, Any]:
    """Return independent circle / cos / sin / helix samples on one θ grid."""
    r = validate_finite(radius, "radius", positive=True)
    thetas = _theta_grid(samples, turns=turns)
    cos_vals = [r * math.cos(th) for th in thetas]
    sin_vals = [r * math.sin(th) for th in thetas]
    circle = [(x, y) for x, y in zip(cos_vals, sin_vals, strict=True)]
    # Close the circle polyline for still spatial figures (one turn worth).
    circle_closed = circle + [circle[0]]
    helix = [(x, y, th) for x, y, th in zip(cos_vals, sin_vals, thetas, strict=True)]
    unit_err = max(abs((x * x + y * y) / (r * r) - 1.0) for x, y in circle)
    return {
        "samples": len(thetas),
        "turns": float(turns),
        "radius": r,
        "theta": thetas,
        "cos": cos_vals,
        "sin": sin_vals,
        "circle": circle,
        "circle_closed": circle_closed,
        "helix": helix,
        "unit_circle_error": unit_err,
    }


def simulate_unit_circle_projection(
    samples: int = DEFAULT_SAMPLES,
    *,
    turns: float = DEFAULT_TURNS,
    radius: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Accept projection identities and return sparse observation rows."""
    pack = sample_projections(samples, turns=turns, radius=radius)
    n_keep = validate_nonnegative_int(sample_count, "sample_count")
    idx = sample_indices(pack["samples"] - 1, n_keep) if n_keep else []
    rows = []
    for k in sorted(idx):
        rows.append(
            {
                "step": k,
                "theta": pack["theta"][k],
                "cos": pack["cos"][k],
                "sin": pack["sin"][k],
                "radius_sq": pack["cos"][k] ** 2 + pack["sin"][k] ** 2,
            }
        )

    # Landmark angles: 0, π/2, π, 3π/2 (independent of the sample grid).
    landmark_error = 0.0
    for th, (ex, ey) in (
        (0.0, (pack["radius"], 0.0)),
        (math.pi / 2, (0.0, pack["radius"])),
        (math.pi, (-pack["radius"], 0.0)),
        (3 * math.pi / 2, (0.0, -pack["radius"])),
    ):
        landmark_error = max(
            landmark_error,
            abs(pack["radius"] * math.cos(th) - ex),
            abs(pack["radius"] * math.sin(th) - ey),
        )

    # Helix shadow vs independent series (same arrays by construction; residual 0).
    helix_xy_error = max(
        abs(hx - cx) + abs(hy - sy)
        for (hx, hy, _), cx, sy in zip(pack["helix"], pack["cos"], pack["sin"], strict=True)
    )

    return {
        "samples": pack["samples"],
        "turns": pack["turns"],
        "radius": pack["radius"],
        "unit_circle_error": pack["unit_circle_error"],
        "landmark_error": landmark_error,
        "helix_xy_error": helix_xy_error,
        "theta": pack["theta"],
        "cos": pack["cos"],
        "sin": pack["sin"],
        "circle_closed": pack["circle_closed"],
        "helix": pack["helix"],
        "samples_rows": rows,
    }


def circle_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still spatial: unit circle alone (independent panel)."""
    pack = res if res is not None else simulate_unit_circle_projection()
    poly = pack["circle_closed"]
    return {
        "title": "円（単位円）",
        "x_title": "x = cos θ",
        "y_title": "y = sin θ",
        "anchors": {
            "east": (pack["radius"], 0.0),
            "north": (0.0, pack["radius"]),
        },
        "elements": [{"type": "polyline", "name": "円", "points": poly}],
    }


def cos_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still spatial: cos vs θ alone (X / 横)."""
    pack = res if res is not None else simulate_unit_circle_projection()
    points = list(zip(pack["theta"], pack["cos"], strict=True))
    return {
        "title": "コサイン = 横",
        "x_title": "θ",
        "y_title": "cos θ",
        "anchors": {"start": (points[0][0], points[0][1])},
        "elements": [{"type": "polyline", "name": "cos", "points": points}],
    }


def sin_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still spatial: sin vs θ alone (Y / 高さ)."""
    pack = res if res is not None else simulate_unit_circle_projection()
    points = list(zip(pack["theta"], pack["sin"], strict=True))
    return {
        "title": "サイン = 高さ",
        "x_title": "θ",
        "y_title": "sin θ",
        "anchors": {"start": (points[0][0], points[0][1])},
        "elements": [{"type": "polyline", "name": "sin", "points": points}],
    }


def helix_plotly_figure(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Plotly figure JSON for the 3D timeline (helix + wall/floor shadows).

    Intended consumer: MAKIMONO browser recipe ``plotly`` (``plotly.min.mjs`` /
    ``newPlot``). FFSS does not ship a custom 3D engine; this is the figure
    payload only. Radius note matches the short: ※半径を1としたとき.
    """
    pack = res if res is not None else simulate_unit_circle_projection()
    xs = [p[0] for p in pack["helix"]]
    ys = [p[1] for p in pack["helix"]]
    zs = [p[2] for p in pack["helix"]]
    # Floor (cos): y=0 plane as (cos, 0, θ); back wall (sin): x=0 as (0, sin, θ).
    floor_x, floor_y, floor_z = xs, [0.0] * len(xs), zs
    wall_x, wall_y, wall_z = [0.0] * len(xs), ys, zs
    # Front circle at θ≈0 plane for the first-turn ring (z = first theta).
    # Use a full closed circle at z=0 for the "円" face.
    n_ring = max(32, pack["samples"] // max(1, int(pack["turns"])))
    ring_th = [TWO_PI * k / n_ring for k in range(n_ring + 1)]
    r = pack["radius"]
    ring_x = [r * math.cos(th) for th in ring_th]
    ring_y = [r * math.sin(th) for th in ring_th]
    ring_z = [0.0] * len(ring_th)

    return {
        "data": [
            {
                "type": "scatter3d",
                "name": "螺旋 (cos, sin, θ)",
                "mode": "lines",
                "x": xs,
                "y": ys,
                "z": zs,
                "line": {"width": 4, "color": "#c9a227"},
            },
            {
                "type": "scatter3d",
                "name": "コサイン = 横",
                "mode": "lines",
                "x": floor_x,
                "y": floor_y,
                "z": floor_z,
                "line": {"width": 3, "color": "#3b6fd8"},
            },
            {
                "type": "scatter3d",
                "name": "サイン = 高さ",
                "mode": "lines",
                "x": wall_x,
                "y": wall_y,
                "z": wall_z,
                "line": {"width": 3, "color": "#d97a2b"},
            },
            {
                "type": "scatter3d",
                "name": "円",
                "mode": "lines",
                "x": ring_x,
                "y": ring_y,
                "z": ring_z,
                "line": {"width": 3, "color": "#444444"},
            },
        ],
        "layout": {
            "title": "単位円の 3D タイムライン（θ 軸）※半径を1としたとき",
            "scene": {
                "xaxis": {"title": "x = cos θ"},
                "yaxis": {"title": "y = sin θ"},
                "zaxis": {"title": "θ"},
                "aspectmode": "manual",
                "aspectratio": {"x": 1, "y": 1, "z": 1.6},
            },
            "legend": {"orientation": "h"},
            "margin": {"l": 0, "r": 0, "t": 48, "b": 0},
        },
        "makimono": {
            "browser_module": "plotly",
            "entry": "newPlot",
            "note": (
                "Build with MAKIMONO tools/build/browser-modules/build.py plotly "
                "and pass this figure to newPlot(root, data, layout)."
            ),
        },
    }
