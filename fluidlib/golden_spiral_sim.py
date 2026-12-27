"""Discrete golden-spiral samples (still geometry, no animation).

Records vendored samples of ``r(θ) = a exp(k θ)`` with
``k = 2 ln(φ)/π`` and accepts that a quarter-turn multiplies the radius
by φ. This is plane geometry, not energy conservation. The golden spiral
does not stop rotational-drag decay.
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_A = 1.0
DEFAULT_N_THETA = 17
DEFAULT_THETA_MAX = 2.0 * math.pi
DEFAULT_RATIO_TOL = 1e-12


def _ssis():
    return load_ssis_reference("golden_spiral_geometry")


def sample_golden_spiral(
    *,
    a: float = DEFAULT_A,
    n_theta: int = DEFAULT_N_THETA,
    theta_max: float = DEFAULT_THETA_MAX,
) -> dict[str, Any]:
    """Discrete SSIS samples of the golden logarithmic spiral."""
    ref = _ssis()
    scale = validate_finite(a, "a", positive=True)
    n_theta = validate_positive_int(n_theta, "n_theta")
    span = validate_finite(theta_max, "theta_max", positive=True)
    if n_theta < 5:
        raise ValueError("n_theta must be at least 5")
    if span < 0.5 * math.pi:
        raise ValueError("theta_max must cover at least one quarter turn")
    facts = ref.golden_spiral_geometry_facts()
    phi = facts["golden_ratio"]
    growth = facts["growth_rate"]
    rows = []
    for i in range(n_theta):
        theta = span * i / (n_theta - 1)
        point = ref.golden_spiral_point(theta, a=scale)
        rows.append(point)
    quarter_checks = []
    max_ratio_err = 0.0
    for row in rows:
        later_theta = row["theta_rad"] + 0.5 * math.pi
        if later_theta > span + 1e-15:
            continue
        later = ref.golden_spiral_radius(later_theta, a=scale)
        ratio = later / row["radius"]
        err = abs(ratio - phi)
        max_ratio_err = max(max_ratio_err, err)
        quarter_checks.append({
            "theta_rad": row["theta_rad"],
            "radius": row["radius"],
            "quarter_radius": later,
            "ratio": ratio,
        })
    if not quarter_checks:
        raise ValueError("no quarter-turn pair on the stated θ grid")
    return {
        "a": scale,
        "n_theta": n_theta,
        "theta_max": span,
        "golden_ratio": phi,
        "growth_rate": growth,
        "samples": numbered_observations(rows),
        "quarter_checks": quarter_checks,
        "max_quarter_ratio_err": max_ratio_err,
        "quarter_turn_accepted": max_ratio_err < DEFAULT_RATIO_TOL,
        "is_geometry": facts["is_geometry"],
        "is_dissipation_law": facts["is_dissipation_law"],
        "golden_spin_conserves_energy": facts["golden_spin_conserves_energy"],
        "stops_rotational_drag_decay": False,
        "animation_played": False,
        "vendor_path": str(ssis_vendor_path("golden_spiral_geometry_reference")),
        "polar_form": facts["polar_form"],
        "growth_rate_definition": facts["growth_rate_definition"],
    }


def spiral_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still Cartesian polyline of discrete golden-spiral samples."""
    data = res if res is not None else sample_golden_spiral()
    points = [(row["x"], row["y"]) for row in data["samples"]]
    if len(points) < 2:
        raise ValueError("spiral still needs at least two samples")
    return {
        "title": "黄金螺旋の離散標本",
        "x_title": "x",
        "y_title": "y",
        "anchors": {
            "始点": points[0],
            "四分の一回転": (data["samples"][4]["x"], data["samples"][4]["y"])
            if len(data["samples"]) > 4
            else points[-1],
        },
        "elements": [{"type": "polyline", "name": "golden_spiral", "points": points}],
    }


def radius_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still radius versus polar angle."""
    data = res if res is not None else sample_golden_spiral()
    points = [(row["theta_rad"], row["radius"]) for row in data["samples"]]
    return {
        "title": "黄金螺旋の半径 r(θ)",
        "x_title": "θ / rad",
        "y_title": "r(θ)",
        "anchors": {
            "θ=0": points[0],
            "四分の一回転": (0.5 * math.pi, data["a"] * data["golden_ratio"]),
        },
        "elements": [{"type": "polyline", "name": "radius", "points": points}],
    }
