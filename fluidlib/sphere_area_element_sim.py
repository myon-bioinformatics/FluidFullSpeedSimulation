"""Discrete spherical area-element acceptance (still patch, no animation).

Sums the vendored patch area ``dA = r² sin θ dθ dφ`` on a stated (θ, φ)
grid and accepts that the sum approaches ``4 π r²`` for a stated radius.
The printed sides ``r dθ`` and ``r sin θ dφ`` stay display labels. This is
a geometric still, not a rotating sphere.
"""

from __future__ import annotations

import math
from typing import Any

from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_RADIUS = 1.0
DEFAULT_N_THETA = 36
DEFAULT_N_PHI = 72
DEFAULT_AREA_REL_TOL = 2e-3


def _ssis():
    return load_ssis_reference("sphere_surface_element")


def discrete_sphere_area(
    *,
    radius: float = DEFAULT_RADIUS,
    n_theta: int = DEFAULT_N_THETA,
    n_phi: int = DEFAULT_N_PHI,
) -> dict[str, Any]:
    """Midpoint sum of vendored ``dA`` over θ ∈ [0, π], φ ∈ [0, 2π]."""
    ref = _ssis()
    r = validate_finite(radius, "radius", positive=True)
    n_theta = validate_positive_int(n_theta, "n_theta")
    n_phi = validate_positive_int(n_phi, "n_phi")
    if n_theta < 4 or n_phi < 4:
        raise ValueError("n_theta and n_phi must be at least 4")
    d_theta = math.pi / n_theta
    d_phi = (2.0 * math.pi) / n_phi
    area = 0.0
    polar_rows = []
    for i in range(n_theta):
        theta = (i + 0.5) * d_theta
        band = 0.0
        sides = ref.spherical_patch_sides(r, theta)
        for _j in range(n_phi):
            patch = ref.spherical_area_element(r, theta, d_theta, d_phi)
            band += patch["area_element"]
        area += band
        polar_rows.append({
            "theta": theta,
            "band_area": band,
            "meridian_side_per_dtheta": sides["meridian_side_per_dtheta"],
            "parallel_side_per_dphi": sides["parallel_side_per_dphi"],
        })
    closed = ref.sphere_surface_area(r)
    rel_err = abs(area - closed) / closed
    facts = ref.sphere_surface_element_display_facts()
    return {
        "radius": r,
        "n_theta": n_theta,
        "n_phi": n_phi,
        "d_theta": d_theta,
        "d_phi": d_phi,
        "discrete_area": area,
        "closed_form_area": closed,
        "rel_area_err": rel_err,
        "area_accepted": rel_err < DEFAULT_AREA_REL_TOL,
        "polar_rows": polar_rows,
        "printed_sides": facts["printed_sides"],
        "printed_area_element": facts["printed_area_element"],
        "printed_surface_integral": facts["printed_surface_integral"],
        "animation_played": False,
        "vendor_path": str(ssis_vendor_path("sphere_surface_element_reference")),
    }


def polar_band_spatial_record(res: dict[str, Any] | None = None) -> dict[str, Any]:
    """Still band area versus polar angle."""
    data = res if res is not None else discrete_sphere_area()
    points = [(row["theta"], row["band_area"]) for row in data["polar_rows"]]
    if len(points) < 2:
        raise ValueError("polar still needs at least two bands")
    return {
        "title": "球面帯の離散面積",
        "x_title": "θ / rad",
        "y_title": "band area",
        "anchors": {
            "赤道付近": points[len(points) // 2],
            "閉形式全面積": (0.0, data["closed_form_area"]),
        },
        "elements": [{"type": "polyline", "name": "band_area", "points": points}],
    }
