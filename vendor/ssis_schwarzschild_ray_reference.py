"""Schwarzschild light-ray closed forms printed beside the bending figure.

Source: https://x.com/matharium/status/2135017724745232756

Horizon radius, photon-sphere radius, and the critical impact parameter:

    r_s = 2 G M / c^2
    r_ph = 3 G M / c^2
    b_c = 3 sqrt(3) G M / c^2

about 5.2 in units of G M / c^2. The weak-field deflection is
4 G M / (c^2 b) and applies only for b much larger than b_c. The printed
34, 49, and 99 degree bends are strong-field labels, not that weak formula.

Horizon and shadow radii stay in ``einstein_gr_reference``. This module
adds the ray thresholds. It does not integrate the orbit equation
d^2 u / d phi^2 + u = 3 G M u^2 / c^2. Aoi owns the identity checks.
"""

from __future__ import annotations

import math

from ssislib.einstein_gr_reference import C_MPS, G_NEWTON, schwarzschild_radius_m
from ssislib.vacuum_validation import _finite

__all__ = (
    "critical_impact_parameter_m",
    "photon_sphere_radius_m",
    "schwarzschild_ray_facts",
    "weak_field_deflection_rad",
)


def photon_sphere_radius_m(mass_kg, *, g_newton=G_NEWTON, c_mps=C_MPS) -> float:
    """Return r_ph = 3 G M / c^2, equal to 1.5 Schwarzschild radii."""
    return 1.5 * schwarzschild_radius_m(mass_kg, g_newton=g_newton, c_mps=c_mps)


def critical_impact_parameter_m(mass_kg, *, g_newton=G_NEWTON, c_mps=C_MPS) -> float:
    """Return b_c = 3 sqrt(3) G M / c^2."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    g = _finite(g_newton, "g_newton", positive=True)
    c = _finite(c_mps, "c_mps", positive=True)
    return 3.0 * math.sqrt(3.0) * g * mass / (c * c)


def weak_field_deflection_rad(mass_kg, impact_parameter_m, *, g_newton=G_NEWTON, c_mps=C_MPS) -> float:
    """Return the weak-field bend 4 G M / (c^2 b), in radians."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    impact = _finite(impact_parameter_m, "impact_parameter_m", positive=True)
    g = _finite(g_newton, "g_newton", positive=True)
    c = _finite(c_mps, "c_mps", positive=True)
    return 4.0 * g * mass / (c * c * impact)


def schwarzschild_ray_facts() -> dict[str, str | float | bool]:
    """Return the printed ray thresholds in units of G M / c^2."""
    return {
        "kind": "schwarzschild-ray",
        "orbit_equation": "d2u/dphi2 + u = 3 G M u^2 / c^2",
        "photon_sphere_over_gm_c2": 3.0,
        "critical_impact_over_gm_c2": 3.0 * math.sqrt(3.0),
        "printed_critical_impact": 5.2,
        "printed_shadow_over_horizon": 2.6,
        "printed_bends_deg": (34.0, 49.0, 99.0),
        "printed_impact_parameters": (10.0, 8.0, 6.0),
        "weak_field_is_not_the_printed_strong_bend": True,
        "aoi_owns_identity_checks": True,
        "ssis_exposes_closed_form": True,
    }
