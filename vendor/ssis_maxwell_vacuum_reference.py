"""Independent Maxwell vacuum light-speed closed-form reference (stdlib only).

Closed-form identity c = 1 / √(μ₀ ε₀) for free-space electromagnetic
propagation. This module does not run a field solver or circuit simulation.
"""

from __future__ import annotations

import math

# SI vacuum constants (CODATA-style defaults used elsewhere in ssislib).
MU_0 = 1.25663706212e-6
EPSILON_0 = 8.8541878128e-12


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


def vacuum_light_speed_mps(
    *,
    mu0: float = MU_0,
    epsilon0: float = EPSILON_0,
) -> float:
    """Return c = 1 / √(μ₀ ε₀) [m/s] for vacuum permeability and permittivity."""
    mu = _finite(mu0, "mu0", positive=True)
    eps = _finite(epsilon0, "epsilon0", positive=True)
    return 1.0 / math.sqrt(mu * eps)
