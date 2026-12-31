"""Discrete ring-stack vs membrane closed form: error comparison (#1118).

The FFS dome layer (``dome_ring_stack_sim``) discretises a spherical shell
into courses whose normalised weights are ``sin(phi_mid) * dphi * radius``
(midpoint rule in the polar angle ``phi`` from the crown).  The SSIS layer
(``spherical_dome_membrane_reference``) owns the closed form: the exact
normalised weight of the cap above a parallel ``phi`` is
``radius * (1 - cos(phi))``, and the hoop force
``N_theta / (q R) = 1 / (1 + cos(phi)) - cos(phi)`` changes sign at
``cos(phi) = (sqrt(5) - 1) / 2`` (about 51.83 degrees).

This module is the numerical comparison between the two, so the workshop
can overlay discrete and closed-form results with a measured error rather
than an eyeballed one.  It reports the cap-weight error at every joint
(midpoint rule, so the error shrinks roughly fourfold when the course
count doubles), and the course bracket in which the discrete hoop sign
first turns tensile, which must contain the exact sign-change angle
whenever the springing is below it.

Deliberately not compared: the ring-stack minimax thrust-line ``H`` and
the membrane horizontal thrust are different quantities (at a hemispheric
springing the membrane meridian is vertical, so its horizontal thrust is
zero, while a thrust line fitted inside a finite thickness still needs
``H > 0``).  Overlaying those two would be a category error; the
comparable quantities are the load discretisation and the hoop regime.
No building-specific dimensions are baked in.
"""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)

_MAX_RINGS = 4096


def _cap_errors(rings: int, radius: float, phi_max: float) -> list[tuple[float, float, float]]:
    """(phi, discrete cap weight, exact cap weight) at each joint."""
    dphi = phi_max / rings
    rows = []
    discrete = 0.0
    for joint in range(rings + 1):
        phi = joint * dphi
        rows.append((phi, discrete, radius * (1.0 - math.cos(phi))))
        if joint < rings:
            discrete += math.sin((joint + 0.5) * dphi) * dphi * radius
    return rows


def simulate_dome_membrane_error(
    rings: int = 24,
    *,
    radius_m: float = 10.0,
    springing_angle_deg: float = 90.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Compare course-discretised cap weights with the membrane exact values.

    Outcome is ``hoop_tensile_zone_present`` when some course midpoint
    samples a tensile hoop force, else ``hoop_compressive_throughout``
    (a springing only just below the exact sign-change angle can still
    sample compressive at every midpoint).
    """
    n = validate_positive_int(rings, "rings")
    if n > _MAX_RINGS:
        raise ValueError(f"rings must be <= {_MAX_RINGS}")
    radius = validate_finite(radius_m, "radius_m", positive=True)
    springing = validate_finite(
        springing_angle_deg, "springing_angle_deg", positive=True
    )
    if springing > 90.0:
        raise ValueError("springing_angle_deg must be <= 90")
    sample_count = validate_nonnegative_int(sample_count, "sample_count")

    phi_max = math.radians(springing)
    dphi = phi_max / n
    rows = _cap_errors(n, radius, phi_max)
    errors = [(abs(d - e), phi) for phi, d, e in rows]
    max_error, max_error_phi = max(errors)
    discrete_total, exact_total = rows[-1][1], rows[-1][2]

    # Convergence check: same comparison with twice as many courses.
    fine_rows = _cap_errors(2 * n, radius, phi_max)
    fine_max_error = max(abs(d - e) for _phi, d, e in fine_rows)
    convergence_ratio = (
        max_error / fine_max_error if fine_max_error > 0.0 else float("inf")
    )

    hoop_zero = math.acos((math.sqrt(5.0) - 1.0) / 2.0)
    first_tensile = None
    for i in range(n):
        mid = (i + 0.5) * dphi
        n_theta = 1.0 / (1.0 + math.cos(mid)) - math.cos(mid)
        if n_theta > 0.0:
            first_tensile = i
            break
    if first_tensile is None:
        bracket = None
        bracket_contains_exact = None
    else:
        # Sign is sampled at course midpoints, so the exact zero lies
        # between the last compressive midpoint and the first tensile one.
        bracket = [
            math.degrees((first_tensile - 0.5) * dphi),
            math.degrees((first_tensile + 0.5) * dphi),
        ]
        bracket_contains_exact = bracket[0] <= math.degrees(hoop_zero) <= bracket[1]

    samples = [
        {
            "angle_deg": math.degrees(phi),
            "discrete_cap_weight_normalised": discrete,
            "exact_cap_weight_normalised": exact,
            "cap_weight_error": discrete - exact,
        }
        for phi, discrete, exact in rows
    ]
    if sample_count:
        samples = [
            samples[round(i * n / max(sample_count - 1, 1))]
            for i in range(min(sample_count, n + 1))
        ]
    return {
        "rings": n,
        "radius_m": radius,
        "springing_angle_deg": springing,
        "outcome": (
            "hoop_tensile_zone_present"
            if first_tensile is not None
            else "hoop_compressive_throughout"
        ),
        "discrete_total_weight_normalised": discrete_total,
        "exact_total_weight_normalised": exact_total,
        "total_weight_error": discrete_total - exact_total,
        "total_weight_relative_error": (
            (discrete_total - exact_total) / exact_total if exact_total else 0.0
        ),
        "max_cap_weight_error": max_error,
        "max_cap_weight_error_angle_deg": math.degrees(max_error_phi),
        "max_cap_weight_error_doubled_rings": fine_max_error,
        "convergence_ratio": convergence_ratio,
        "hoop_zero_angle_deg": math.degrees(hoop_zero),
        "first_tensile_course": first_tensile,
        "hoop_bracket_deg": bracket,
        "hoop_bracket_width_deg": math.degrees(dphi) if bracket else None,
        "hoop_bracket_contains_exact": bracket_contains_exact,
        "samples": numbered_observations(samples),
    }
