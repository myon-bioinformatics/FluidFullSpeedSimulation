"""Independent analytic reference for a uniform chain falling onto a scale (stdlib only).

For a uniform chain of mass ``M`` and length ``L`` released from rest just
touching a scale, the scale supports both the landed static mass ``M*(y/L)``
and the momentum flux ``dp/dt = v * dm/dt = 2*M*g*(y/L)``, giving a total
scale reading ``3*M*(y/L) = 3*M*(t/T)^2`` during fall (peaking at ``3*M``)
before settling to ``M`` after ``T = sqrt(2*L/g)``.

The module letter ``y`` is the fallen length. The falling-chain video
writes the same fraction as ``x/L`` in ``F = 3Mg·x/L``. Verified sampled
labels are 1.59 Mg during the fall and 1.00 Mg at rest; other scale
ticks are not registered here.
"""

from __future__ import annotations

import math

from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.vacuum_validation import _finite


def falling_chain_scale(
    time_s: float,
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
) -> dict[str, float | bool]:
    """Return closed-form static, impulse, and total scale mass at ``time_s``."""
    t = _finite(time_s, "time_s", nonnegative=True)
    m = _finite(mass_kg, "mass_kg", positive=True)
    length = _finite(length_m, "length_m", positive=True)
    g = _finite(gravity, "gravity", positive=True)

    t_end = math.sqrt((2.0 * length) / g)
    if t <= t_end:
        y = 0.5 * g * t * t
        frac = min(1.0, y / length)
        static_mass = m * frac
        impulse_mass = 2.0 * static_mass
        scale_mass = 3.0 * static_mass
        falling = True
    else:
        y = length
        static_mass = m
        impulse_mass = 0.0
        scale_mass = m
        falling = False

    return {
        "time_s": t,
        "fall_duration_s": t_end,
        "falling": falling,
        "fallen_length_m": y,
        "static_mass_kg": static_mass,
        "impulse_mass_kg": impulse_mass,
        "scale_mass_kg": scale_mass,
        "max_scale_mass_kg": 3.0 * m,
    }
