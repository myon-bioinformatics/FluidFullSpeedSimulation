"""Independent Coulomb friction closed-form reference (stdlib only).

SI units: newton (N). Coefficients of friction are dimensionless.

The Atwood and incline exam model uses kinetic friction internally. The
frictionless banked-curve speed stays in ``banked_curve``. This module
exposes the friction laws themselves.

Sign conventions
----------------
- Normal force ``N ≥ 0`` and coefficients ``μ ≥ 0``.
- Kinetic friction magnitude is ``μ_k N``.
- Static friction cannot exceed ``μ_s N``.
"""

from __future__ import annotations

from ssislib.vacuum_validation import _finite

__all__ = (
    "kinetic_friction_force",
    "static_friction_limit",
)


def kinetic_friction_force(mu_k: float, normal_n: float) -> float:
    """Return kinetic friction magnitude ``μ_k N`` [N]."""
    coefficient = _finite(mu_k, "mu_k", nonnegative=True)
    normal = _finite(normal_n, "normal_n", nonnegative=True)
    return _finite(coefficient * normal, "kinetic_friction_force")


def static_friction_limit(mu_s: float, normal_n: float) -> float:
    """Return the static friction limit ``μ_s N`` [N]."""
    coefficient = _finite(mu_s, "mu_s", nonnegative=True)
    normal = _finite(normal_n, "normal_n", nonnegative=True)
    return _finite(coefficient * normal, "static_friction_limit")
