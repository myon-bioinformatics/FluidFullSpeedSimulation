"""Independent Einstein special/general relativity closed-form reference (stdlib only).

Closed-form identities for Lorentz time dilation and the Schwarzschild horizon /
photon-sphere shadow radii. These functions do not run, fit or validate a
particular simulation engine. White-hole and wormhole metrics are named only as
out-of-scope topology flags for Aoi; no numeric spacetime solvers live here.
"""

from __future__ import annotations

import math

# CODATA-consistent SI defaults (same values as exam_science_common).
G_NEWTON = 6.67430e-11
C_MPS = 299792458.0

# Named topology flags for Aoi / docs — not numeric solvers.
WHITE_HOLE_FLAG = "white_hole"
WORMHOLE_FLAG = "wormhole"


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value


def lorentz_time_factor(beta: float) -> float:
    """Return √(1 − β²) for |β| < 1 (reject |β| ≥ 1)."""
    b = _finite(beta, "beta")
    if abs(b) >= 1.0:
        raise ValueError("beta must satisfy |beta| < 1")
    return math.sqrt(1.0 - b * b)


def proper_time(coordinate_time_s: float, beta: float) -> float:
    """Return τ = t √(1 − β²) for inertial motion at constant β."""
    t = _finite(coordinate_time_s, "coordinate_time_s")
    return t * lorentz_time_factor(beta)


def schwarzschild_radius_m(
    mass_kg: float,
    *,
    g_newton: float = G_NEWTON,
    c_mps: float = C_MPS,
) -> float:
    """Return the Schwarzschild radius r_s = 2 G M / c² [m]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    g = _finite(g_newton, "g_newton", positive=True)
    c = _finite(c_mps, "c_mps", positive=True)
    return 2.0 * g * mass / (c * c)


def schwarzschild_shadow_radius_m(
    mass_kg: float,
    *,
    g_newton: float = G_NEWTON,
    c_mps: float = C_MPS,
) -> float:
    """Return the critical shadow radius r_sh = √27 · G M / c² [m].

    Equivalent to (√27 / 2) r_s for the Schwarzschild photon sphere.
    """
    mass = _finite(mass_kg, "mass_kg", positive=True)
    g = _finite(g_newton, "g_newton", positive=True)
    c = _finite(c_mps, "c_mps", positive=True)
    return math.sqrt(27.0) * g * mass / (c * c)


def shadow_over_horizon_ratio() -> float:
    """Return the constant ratio r_sh / r_s = √27 / 2."""
    return math.sqrt(27.0) / 2.0


def prediction_catalog() -> list[dict[str, str]]:
    """Named Einstein predictions with observation status labels only.

    Numeric GR solvers, waveform templates and ray tracers are not provided.
    """
    return [
        {"id": "gravitational_lensing", "status": "confirmed"},
        {"id": "gravitational_waves", "status": "confirmed"},
        {"id": "time_dilation", "status": "confirmed"},
        {"id": "black_hole_shadow", "status": "confirmed"},
        {"id": WHITE_HOLE_FLAG + "s", "status": "unconfirmed"},
        {"id": WORMHOLE_FLAG + "s", "status": "unconfirmed"},
    ]
