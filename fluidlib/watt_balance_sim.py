"""Discrete-time calculus & work-equivalence simulation for Watt balance (stdlib only).

Integrates a time-varying coil velocity profile v(t) via trapezoidal rule to
verify that integrated electrical work integral(V(t)*I dt) matches mechanical
gravitational work m*g*delta_z independent of the magnetic flux factor B*L,
with optional intermediate-time samples.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List


def _finite_pos(value: Any, name: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(float(value)) or float(value) <= 0.0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(value)


def simulate_watt_balance_sweep(
    mass_kg: float,
    bl_factor: float,
    *,
    v_peak_mps: float = 0.004,
    duration_s: float = 2.0,
    steps: int = 200,
    gravity: float = 9.80665,
    sample_count: int = 0,
) -> Dict[str, Any]:
    """Integrate a smooth sinusoidal velocity sweep v(t) = v_peak * sin^2(pi*t/T)."""
    m = _finite_pos(mass_kg, "mass_kg")
    bl = _finite_pos(bl_factor, "bl_factor")
    vp = _finite_pos(v_peak_mps, "v_peak_mps")
    dur = _finite_pos(duration_s, "duration_s")
    g = _finite_pos(gravity, "gravity")
    if type(steps) is not int or steps < 2:
        raise ValueError("steps must be an integer >= 2")
    if type(sample_count) is not int or sample_count < 0:
        raise ValueError("sample_count must be a nonnegative integer")

    i_static = (m * g) / bl
    dt = dur / steps

    z = 0.0
    w_elec = 0.0
    v_prev = 0.0
    emf_prev = 0.0
    samples: List[Dict[str, float]] = []
    stride = max(1, steps // sample_count) if sample_count > 0 else 0

    for k in range(1, steps + 1):
        t = k * dt
        s = math.sin(math.pi * t / dur)
        v_cur = vp * s * s
        emf_cur = bl * v_cur
        z += 0.5 * (v_prev + v_cur) * dt
        w_elec += 0.5 * (emf_prev + emf_cur) * i_static * dt
        v_prev = v_cur
        emf_prev = emf_cur
        if stride and (k % stride == 0 or k == steps):
            samples.append({
                "time_s": t,
                "velocity_mps": v_cur,
                "displacement_m": z,
                "voltage_v": emf_cur,
                "electrical_work_j": w_elec,
                "mechanical_work_j": m * g * z,
            })

    w_mech = m * g * z
    rel_err = abs(w_elec - w_mech) / max(w_mech, 1e-18)
    return {
        "displacement_m": z,
        "static_current_a": i_static,
        "electrical_work_j": w_elec,
        "mechanical_work_j": w_mech,
        "rel_work_err": rel_err,
        "inferred_mass_kg": w_elec / (g * z),
        "samples": samples,
    }
