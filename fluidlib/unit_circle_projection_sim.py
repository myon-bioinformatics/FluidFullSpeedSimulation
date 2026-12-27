"""Discrete unit-circle → sin/cos projection acceptance (stdlib; no animation).

Samples θ on the unit circle and accepts:
  - cos²θ + sin²θ = 1
  - independent series: x(θ)=cosθ, y(θ)=sinθ
  - helix (cosθ, sinθ, θ) projects to those series

The 3D timeline is a DRAgoWing ``spatial_figure`` record (``dims=3``);
DRAgoWing draws it, and this module does not embed Three.js, Plotly JSON or a
custom WebGL timeline.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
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
        "samples_rows": numbered_observations(rows),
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
        "x_title": "θ / rad",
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
        "x_title": "θ / rad",
        "y_title": "sin θ",
        "anchors": {"start": (points[0][0], points[0][1])},
        "elements": [{"type": "polyline", "name": "sin", "points": points}],
    }


def helix_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """3D timeline spatial: helix (cos θ, sin θ, θ) with floor/wall shadows and the unit circle.

    Returns DRAgoWing ``spatial_figure`` arguments (``dims=3``); DRAgoWing owns
    the Plotly drawing. The box is x:y:z = 1:1:1.6 because θ (0..4π) on z would
    otherwise draw about 6.3× taller than the radius-1 circle. ※半径を1としたとき.
    """
    pack = res if res is not None else simulate_unit_circle_projection()
    helix = [list(p) for p in pack["helix"]]
    # Floor (cos): y=0 plane as (cos, 0, θ); back wall (sin): x=0 as (0, sin, θ).
    floor = [[x, 0.0, z] for x, _, z in helix]
    wall = [[0.0, y, z] for _, y, z in helix]
    # Closed circle at z=0 for the "円" face.
    n_ring = max(32, pack["samples"] // max(1, int(pack["turns"])))
    r = pack["radius"]
    ring = [[r * math.cos(TWO_PI * k / n_ring), r * math.sin(TWO_PI * k / n_ring), 0.0]
            for k in range(n_ring + 1)]
    lines = (
        ("螺旋 (cos, sin, θ)", helix, "#c9a227", 4),
        ("コサイン = 横", floor, "#3b6fd8", 3),
        ("サイン = 高さ", wall, "#d97a2b", 3),
        ("円", ring, "#444444", 3),
    )
    return {
        "dims": 3,
        "title": "単位円の 3D タイムライン（θ 軸）※半径を1としたとき",
        "x_title": "x = cos θ",
        "y_title": "y = sin θ",
        "z_title": "θ",
        "aspect": {"x": 1, "y": 1, "z": 1.6},
        "legend_orientation": "h",
        "margin": {"l": 0, "r": 0, "t": 48, "b": 0},
        "elements": [
            {"type": "polyline", "name": name, "color": color, "width": width, "points": points}
            for name, points, color, width in lines
        ],
    }
