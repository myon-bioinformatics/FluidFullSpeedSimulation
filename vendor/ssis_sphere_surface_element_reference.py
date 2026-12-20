"""Spherical surface-element closed forms (stdlib only).

Printed identity
----------------
Source: https://x.com/mathemetica/status/2133830257669246995

On a sphere of radius ``r``, the polar and azimuthal sides of a surface
patch are ``r dθ`` and ``r sin θ dφ``, so

``dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ``.

The surface integral of a scalar ``f(θ, φ)`` is

``∫∫_S f(θ, φ) dA = ∫_0^{2π} ∫_0^π f(θ, φ) r² sin θ dθ dφ``.

This module records the physics closed forms that follow from that
element: the patch area ``dA``, the sphere area ``4 π r²``, and the
constant-``f`` surface integral ``4 π r² f``. It does not invent a
second integrator. When a numerical polar integral is requested, the
check ``∫_0^π sin θ dθ = 2`` reuses ``ssislib.calculus.integrate_simpson``.

The spherical-coordinate identity itself is mathematics. Aoi trig-core
G8 owns spherical-triangle sine/cosine/Napier checks, not this area
element. SciSeqInfSuites adds only the missing physics surface closed
forms.
"""

from __future__ import annotations

import math

from ssislib.calculus import integrate_simpson
from ssislib.vacuum_validation import _finite

PRINTED_SIDES = ("r dθ", "r sin θ dφ")
PRINTED_AREA_ELEMENT = "r² sin θ dθ dφ"
PRINTED_SURFACE_INTEGRAL = "∫_0^{2π} ∫_0^π f(θ,φ) r² sin θ dθ dφ"
DEFAULT_POLAR_SIMPSON_STEPS = 200


def spherical_patch_sides(
    radius: float,
    theta: float,
) -> dict[str, float]:
    """Return the printed side lengths ``r dθ`` and ``r sin θ dφ`` per unit angle."""
    r = _finite(radius, "radius", positive=True)
    polar = _polar_angle(theta)
    return {
        "radius": r,
        "theta": polar,
        "meridian_side_per_dtheta": r,
        "parallel_side_per_dphi": r * math.sin(polar),
    }


def spherical_area_element(
    radius: float,
    theta: float,
    d_theta: float,
    d_phi: float,
) -> dict[str, float]:
    """Return ``dA = r² sin θ dθ dφ`` for a spherical patch."""
    r = _finite(radius, "radius", positive=True)
    polar = _polar_angle(theta)
    delta_theta = _finite(d_theta, "d_theta")
    delta_phi = _finite(d_phi, "d_phi")
    area = r * r * math.sin(polar) * delta_theta * delta_phi
    return {
        "radius": r,
        "theta": polar,
        "d_theta": delta_theta,
        "d_phi": delta_phi,
        "area_element": area,
    }


def sphere_surface_area(radius: float) -> float:
    """Return the closed sphere area ``4 π r²``."""
    r = _finite(radius, "radius", positive=True)
    return 4.0 * math.pi * r * r


def sphere_constant_surface_integral(radius: float, value: float) -> float:
    """Return ``∫∫_S f dA = 4 π r² f`` when ``f`` is the constant ``value``."""
    return sphere_surface_area(radius) * _finite(value, "value")


def polar_sine_integral(*, steps: int = DEFAULT_POLAR_SIMPSON_STEPS) -> float:
    """Return ``∫_0^π sin θ dθ`` via ``integrate_simpson`` (closed form 2)."""
    if type(steps) is not int or steps < 2 or steps % 2 != 0:
        raise ValueError("steps must be a positive even integer")
    return integrate_simpson(math.sin, 0.0, math.pi, steps=steps)


def sphere_area_from_polar_integral(
    radius: float,
    *,
    steps: int = DEFAULT_POLAR_SIMPSON_STEPS,
) -> dict[str, float]:
    """Return sphere area from ``2 π r² ∫_0^π sin θ dθ``, reusing Simpson."""
    r = _finite(radius, "radius", positive=True)
    polar = polar_sine_integral(steps=steps)
    area = 2.0 * math.pi * r * r * polar
    return {
        "radius": r,
        "polar_sine_integral": polar,
        "area_from_integral": area,
        "closed_form_area": sphere_surface_area(r),
    }


def sphere_surface_element_display_facts() -> dict[str, str | bool]:
    """Return the printed spherical-area wording, labeled as display facts."""
    return {
        "source": "https://x.com/mathemetica/status/2133830257669246995",
        "printed_sides": "r dθ and r sin θ dφ",
        "printed_area_element": PRINTED_AREA_ELEMENT,
        "printed_surface_integral": PRINTED_SURFACE_INTEGRAL,
        "mostly_mathematics": True,
        "ssis_owns_physics_closed_forms": True,
        "invents_second_integrator": False,
    }


def _polar_angle(theta: float) -> float:
    polar = _finite(theta, "theta", nonnegative=True)
    if polar > math.pi:
        raise ValueError("theta must lie in [0, π]")
    return polar
