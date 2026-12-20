"""Golden logarithmic-spiral geometry as a physics curve helper (stdlib only).

The polar closed form is

    φ = (1 + √5) / 2
    k = 2 ln(φ) / π
    r(θ) = a exp(k θ)

so that the radius multiplies by φ after each quarter turn Δθ = π/2.

This is plane geometry. It is not a dissipation law, not a damping
coefficient, and not a claim that a golden spin conserves energy.
Aoi owns the identity checks for φ and the quarter-turn multiplier.
SciSeqInfSuites exposes the closed form for physics consumers.

Cartesian samples reuse ``ssislib.math_primitives.from_polar``. Finite
inputs reuse ``ssislib.vacuum_validation._finite``. The Fresnel / Euler
spiral is a different curve (κ = π t) and is not overloaded here.
"""

from __future__ import annotations

import math

from ssislib.math_primitives import from_polar
from ssislib.vacuum_validation import _finite

__all__ = (
    "golden_ratio",
    "golden_spiral_geometry_facts",
    "golden_spiral_growth_rate",
    "golden_spiral_point",
    "golden_spiral_radius",
    "golden_spiral_state",
)


def golden_ratio() -> float:
    """Return the golden ratio φ = (1 + √5) / 2."""
    return 0.5 * (1.0 + math.sqrt(5.0))


def golden_spiral_growth_rate() -> float:
    """Return k = 2 ln(φ) / π so r multiplies by φ each quarter turn."""
    return 2.0 * math.log(golden_ratio()) / math.pi


def golden_spiral_radius(theta_rad: float, *, a: float = 1.0) -> float:
    """Return r(θ) = a exp(k θ) for the golden logarithmic spiral."""
    theta = _finite(theta_rad, "theta_rad")
    scale = _finite(a, "a", positive=True)
    try:
        radius = scale * math.exp(golden_spiral_growth_rate() * theta)
    except OverflowError as error:
        raise ValueError("golden spiral radius is not finite") from error
    if not math.isfinite(radius):
        raise ValueError("golden spiral radius is not finite")
    return radius


def golden_spiral_point(
    theta_rad: float,
    *,
    a: float = 1.0,
) -> dict[str, float]:
    """Return polar and Cartesian coordinates on the golden spiral."""
    theta = _finite(theta_rad, "theta_rad")
    scale = _finite(a, "a", positive=True)
    radius = golden_spiral_radius(theta, a=scale)
    x, y = from_polar(radius, theta)
    return {
        "theta_rad": theta,
        "a": scale,
        "radius": radius,
        "x": x,
        "y": y,
        "growth_rate": golden_spiral_growth_rate(),
        "golden_ratio": golden_ratio(),
    }


def golden_spiral_state(
    theta_rad: float,
    *,
    a: float = 1.0,
) -> dict[str, float | bool]:
    """Return the closed-form spiral sample, labeled as geometry only."""
    point = golden_spiral_point(theta_rad, a=a)
    return {
        **point,
        "quarter_turn_radius_ratio": golden_ratio(),
        "is_geometry": True,
        "is_dissipation_law": False,
        "golden_spin_conserves_energy": False,
    }


def golden_spiral_geometry_facts() -> dict[str, str | float | bool]:
    """Return geometry labels for the golden logarithmic spiral."""
    phi = golden_ratio()
    return {
        "kind": "geometry",
        "polar_form": "r(θ) = a exp(k θ)",
        "golden_ratio_definition": "φ = (1 + √5) / 2",
        "growth_rate_definition": "k = 2 ln(φ) / π",
        "golden_ratio": phi,
        "growth_rate": golden_spiral_growth_rate(),
        "quarter_turn_radius_multiplier": phi,
        "is_geometry": True,
        "is_dissipation_law": False,
        "golden_ratio_self_similarity_is_dissipation": False,
        "golden_spin_conserves_energy": False,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
