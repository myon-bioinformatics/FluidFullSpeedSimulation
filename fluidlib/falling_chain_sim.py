"""Discrete-time momentum-flux & impulse conservation sim for a falling chain (stdlib only).

Integrates free-fall landing of a uniform chain onto a scale over discrete
steps, summing static landed weight and momentum flux dp/dt = v * dm/dt, and
verifies time-averaged scale reading equals M (total impulse = M*g*T).
"""

from __future__ import annotations

import math
from typing import Any, Dict

from .exam_science_common import STANDARD_GRAVITY_MPS2
from .simulation_inputs import validate_finite


def simulate_falling_chain(
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
    steps: int = 2000,
) -> Dict[str, Any]:
    """Integrate falling-chain scale force over ``steps`` uniform time intervals."""
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    g = validate_finite(gravity, "gravity", positive=True)
    if type(steps) is not int or steps < 10:
        raise ValueError("steps must be an integer >= 10")

    lam = m / length
    t_end = math.sqrt((2.0 * length) / g)
    dt = t_end / steps

    landed_mass = 0.0
    total_impulse = 0.0
    peak_force_n = 0.0

    for k in range(1, steps + 1):
        t_mid = (k - 0.5) * dt
        v_mid = g * t_mid
        dm = lam * v_mid * dt
        f_static = (landed_mass + 0.5 * dm) * g
        landed_mass += dm
        f_impulse = (v_mid * dm) / dt
        f_total = f_static + f_impulse
        peak_force_n = max(peak_force_n, f_total)
        total_impulse += f_total * dt

    expected_impulse = m * g * t_end
    rel_impulse_err = abs(total_impulse - expected_impulse) / expected_impulse
    rel_mass_err = abs(landed_mass - m) / m
    return {
        "fall_duration_s": t_end,
        "peak_scale_mass_kg": peak_force_n / g,
        "mean_scale_mass_kg": total_impulse / (g * t_end),
        "rel_impulse_err": rel_impulse_err,
        "rel_mass_err": rel_mass_err,
    }
