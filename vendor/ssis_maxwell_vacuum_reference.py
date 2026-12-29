"""Independent Maxwell vacuum light-speed closed-form reference (stdlib only).

Closed-form identity c = 1 / √(μ₀ ε₀) for free-space electromagnetic
propagation. This module does not run a field solver or circuit simulation.
"""

from __future__ import annotations

import math

from ssislib.exam_science_common import EPSILON_0
from ssislib.vacuum_validation import _finite

# SI vacuum constants (CODATA-style defaults used elsewhere in ssislib).
MU_0 = 1.25663706212e-6


def vacuum_light_speed_mps(
    *,
    mu0: float = MU_0,
    epsilon0: float = EPSILON_0,
) -> float:
    """Return c = 1 / √(μ₀ ε₀) [m/s] for vacuum permeability and permittivity."""
    mu = _finite(mu0, "mu0", positive=True)
    eps = _finite(epsilon0, "epsilon0", positive=True)
    return 1.0 / math.sqrt(mu * eps)
