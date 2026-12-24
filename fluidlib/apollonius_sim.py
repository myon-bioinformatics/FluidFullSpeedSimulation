"""Discrete samples of the circle of Apollonius (stdlib, no animation).

Points A and B sit on the x-axis. The acceptance samples a circle and
checks that the distance ratio stays constant, and that a circle through
A and B meets it at right angles. The closed circle formula is the Aoi
identity; this module only evaluates it to place the samples. The
line-charge potential lives in SciSeqInfSuites.
"""

from __future__ import annotations

import math

from fluidlib.simulation_inputs import validate_finite, validate_positive_int


def _ratio(value: float) -> float:
    ratio = validate_finite(value, "ratio", positive=True)
    if ratio == 1.0:
        raise ValueError("ratio 1 is the perpendicular bisector, not a circle")
    return ratio


def circle_of_apollonius(ratio: float = 2.0, half_separation_m: float = 1.0) -> tuple[float, float]:
    checked = _ratio(ratio)
    half = validate_finite(half_separation_m, "half_separation_m", positive=True)
    centre = -half * (1.0 + checked * checked) / (1.0 - checked * checked)
    radius = abs(2.0 * half * checked / (1.0 - checked * checked))
    return centre, radius


def sample_apollonius(
    *,
    ratio: float = 2.0,
    half_separation_m: float = 1.0,
    samples: int = 24,
    field_height_m: float = 1.0,
) -> dict:
    centre, radius = circle_of_apollonius(ratio, half_separation_m)
    count = validate_positive_int(samples, "samples")
    if count < 4:
        raise ValueError("samples must be >= 4")
    height = validate_finite(field_height_m, "field_height_m", positive=True)
    half = float(half_separation_m)
    ratios = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        x = centre + radius * math.cos(angle)
        y = radius * math.sin(angle)
        left = math.hypot(x + half, y)
        right = math.hypot(x - half, y)
        ratios.append(left / right)
    spread = max(ratios) - min(ratios)
    field_radius = math.hypot(half, height)
    centre_gap = math.hypot(centre, height)
    orthogonal_gap = abs(centre_gap * centre_gap - radius * radius - field_radius * field_radius)
    return {
        "schema": "apollonius-sample/v1",
        "ratio": float(ratio),
        "centre_m": centre,
        "radius_m": radius,
        "samples": count,
        "ratio_min": min(ratios),
        "ratio_max": max(ratios),
        "ratio_spread": spread,
        "orthogonal_gap_m2": orthogonal_gap,
        "ratio_ok": spread < 1e-12,
        "orthogonal_ok": orthogonal_gap < 1e-12,
    }
