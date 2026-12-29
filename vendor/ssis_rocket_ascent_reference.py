"""Closed-form Tsiolkovsky rocket equation reference with uniform gravity."""

import math

from ssislib.exam_science_common import EXAM_GRAVITY_MPS2
from ssislib.math_primitives import log1p_ramp
from ssislib.vacuum_validation import _finite


def rocket_tsiolkovsky_burnout(
    *,
    initial_mass_kg: float = 1000.0,
    dry_mass_kg: float = 200.0,
    exhaust_vel_mps: float = 2500.0,
    burn_rate_kg_s: float = 20.0,
    g_mps2: float = EXAM_GRAVITY_MPS2,
) -> dict[str, float]:
    """Return burn time, burnout velocity, and burnout altitude for vertical ascent."""
    m0 = _finite(initial_mass_kg, "initial_mass_kg", positive=True)
    md = _finite(dry_mass_kg, "dry_mass_kg", positive=True)
    if md >= m0:
        raise ValueError("dry_mass_kg must be < initial_mass_kg")
    vex = _finite(exhaust_vel_mps, "exhaust_vel_mps", positive=True)
    mdot = _finite(burn_rate_kg_s, "burn_rate_kg_s", positive=True)
    g = _finite(g_mps2, "g_mps2", nonnegative=True)

    fuel = m0 - md
    t_burn = fuel / mdot
    u = fuel / md
    mass_ratio = 1.0 + u
    ln_ratio = math.log1p(u)
    v_burnout = vex * ln_ratio - g * t_burn
    h_burnout = vex * (md / mdot) * log1p_ramp(u) - 0.5 * g * t_burn * t_burn

    return {
        "burn_time_s": t_burn,
        "mass_ratio": mass_ratio,
        "burnout_velocity_mps": v_burnout,
        "burnout_altitude_m": h_burnout,
    }
