"""Discrete-time calculus & work-equivalence simulation for Watt balance (stdlib only).

Integrates a time-varying coil velocity profile v(t) via trapezoidal rule to
verify that integrated electrical work integral(V(t)*I dt) matches mechanical
gravitational work m*g*delta_z independent of the magnetic flux factor B*L.
"""

from __future__ import annotations

import math
from typing import Any, Dict

from .exam_science_common import STANDARD_GRAVITY_MPS2
from .simulation_inputs import validate_finite


def simulate_watt_balance_sweep(
    mass_kg: float,
    bl_factor: float,
    *,
    v_peak_mps: float = 0.004,
    duration_s: float = 2.0,
    steps: int = 200,
    gravity: float = STANDARD_GRAVITY_MPS2,
) -> Dict[str, Any]:
    """Integrate a smooth sinusoidal velocity sweep v(t) = v_peak * sin^2(pi*t/T)."""
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    bl = validate_finite(bl_factor, "bl_factor", positive=True)
    vp = validate_finite(v_peak_mps, "v_peak_mps", positive=True)
    dur = validate_finite(duration_s, "duration_s", positive=True)
    g = validate_finite(gravity, "gravity", positive=True)
    if type(steps) is not int or steps < 2:
        raise ValueError("steps must be an integer >= 2")

    i_static = (m * g) / bl
    dt = dur / steps

    z = 0.0
    w_elec = 0.0
    v_prev = 0.0
    emf_prev = 0.0

    for k in range(1, steps + 1):
        t = k * dt
        s = math.sin(math.pi * t / dur)
        v_cur = vp * s * s
        emf_cur = bl * v_cur
        z += 0.5 * (v_prev + v_cur) * dt
        w_elec += 0.5 * (emf_prev + emf_cur) * i_static * dt
        v_prev = v_cur
        emf_prev = emf_cur

    w_mech = m * g * z
    rel_err = abs(w_elec - w_mech) / max(w_mech, 1e-18)
    return {
        "displacement_m": z,
        "static_current_a": i_static,
        "electrical_work_j": w_elec,
        "mechanical_work_j": w_mech,
        "rel_work_err": rel_err,
        "inferred_mass_kg": w_elec / (g * z),
    }
