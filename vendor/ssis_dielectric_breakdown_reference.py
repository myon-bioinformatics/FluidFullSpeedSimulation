"""Dielectric-breakdown closed forms for the empty cloud-to-ground gap (stdlib only).

Printed model
-------------
Source: https://x.com/matharium/status/2135455197409444218

Between cloud and ground the potential solves ``∇²φ = 0``. A new cell is
chosen with odds proportional to ``|∇φ|^η``. With no channel yet, and with
the side walls carrying no horizontal flux, that Laplace problem has the
closed form

    ``φ(y) = φ_ground + (φ_cloud − φ_ground) y / H``,

and the field magnitude is the constant ``|φ_cloud − φ_ground| / H``.
``y = 0`` is the ground and ``y = H`` is the cloud.

Once a channel is present the field is no longer this closed form. The
growth walk and the discrete Laplace solve are simulation, not formulas in
this module. The caption dimension near 1.71 is not printed in the video
and is not a closed form here.

Parallel-plate capacitance stays in ``parallel_plate_capacitor_reference``.
This module records only the empty-gap potential, the field magnitude, and
the growth weights ``|∇φ|^η``.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

PRINTED_LAPLACE = "∇²φ = 0"
PRINTED_ODDS = "p ∝ |∇φ|^η"
PRINTED_ETA = (0.5, 1.0, 1.6, 2.0, 4.0)


def _positive_height(height: float) -> float:
    return _finite(height, "height", positive=True)


def empty_gap_potential(
    y: float,
    height: float,
    phi_ground: float,
    phi_cloud: float,
) -> float:
    """Return the empty-gap potential at height ``y`` above the ground."""
    gap = _positive_height(height)
    level = _finite(y, "y", nonnegative=True)
    if level > gap:
        raise ValueError("y must lie in [0, height]")
    ground = _finite(phi_ground, "phi_ground")
    cloud = _finite(phi_cloud, "phi_cloud")
    return ground + (cloud - ground) * level / gap


def empty_gap_field_magnitude(
    height: float,
    phi_ground: float,
    phi_cloud: float,
) -> float:
    """Return the constant empty-gap field magnitude ``|Δφ| / H``."""
    gap = _positive_height(height)
    ground = _finite(phi_ground, "phi_ground")
    cloud = _finite(phi_cloud, "phi_cloud")
    return abs(cloud - ground) / gap


def growth_weight(field_magnitude: float, eta: float) -> float:
    """Return the breakdown weight ``|∇φ|^η``."""
    field = _finite(field_magnitude, "field_magnitude", nonnegative=True)
    exponent = _finite(eta, "eta", nonnegative=True)
    if field == 0.0 and exponent == 0.0:
        return 1.0
    return field ** exponent


def growth_probabilities(weights: list[float] | tuple[float, ...]) -> tuple[float, ...]:
    """Normalize nonnegative weights to probabilities."""
    if type(weights) not in (list, tuple) or not weights:
        raise ValueError("weights must be a nonempty list or tuple")
    cleaned = tuple(
        _finite(weight, f"weights[{index}]", nonnegative=True)
        for index, weight in enumerate(weights)
    )
    total = sum(cleaned)
    if total <= 0.0:
        raise ValueError("weights must sum to a positive value")
    # A finite set of finite weights can overflow when summed. Scale only
    # in that case, preserving the ordinary normalization path.
    if not math.isfinite(total):
        largest = max(cleaned)
        cleaned = tuple(weight / largest for weight in cleaned)
        total = sum(cleaned)
    return tuple(weight / total for weight in cleaned)


def half_odds_site_fraction(probabilities: list[float] | tuple[float, ...]) -> float:
    """Return the smallest site fraction whose sorted probabilities reach one half."""
    probs = growth_probabilities(probabilities) if abs(sum(probabilities) - 1.0) > 1e-12 else tuple(
        _finite(value, "probability", nonnegative=True) for value in probabilities
    )
    if abs(sum(probs) - 1.0) > 1e-9:
        raise ValueError("probabilities must sum to 1")
    ordered = sorted(probs, reverse=True)
    running = 0.0
    for index, value in enumerate(ordered, start=1):
        running += value
        if running >= 0.5:
            return index / len(ordered)
    return 1.0


def dielectric_breakdown_display_facts() -> dict[str, str | bool | tuple[float, ...]]:
    """Return the printed dielectric-breakdown wording, labeled as display facts."""
    return {
        "source": "https://x.com/matharium/status/2135455197409444218",
        "printed_laplace": PRINTED_LAPLACE,
        "printed_odds": PRINTED_ODDS,
        "printed_eta": PRINTED_ETA,
        "video_prints_fractal_dimension": False,
        "empty_gap_has_closed_form": True,
        "channel_field_has_closed_form": False,
        "ssis_owns_growth_walk": False,
    }
