"""Discrete-time momentum-flux & impulse conservation sim for a falling chain (stdlib only).

Integrates free-fall landing of a uniform chain onto a scale over discrete
midpoint steps. Evaluating landed mass at the step midpoint
``landed_mass + 0.5 * dm`` matches ``t_mid = (k - 0.5) * dt`` so the impulse
integral ``sum(F_total * dt)`` achieves second-order O(dt^2) accuracy and
preserves total impulse ``M * g * T``. Also returns sampled intermediate-time
weights (static, impulse, total) and effective coefficients.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List


def _finite_pos(value: Any, name: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(float(value)) or float(value) <= 0.0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(value)


def simulate_falling_chain(
    *,
    mass_kg: float = 1.0,
    length_m: float = 1.0,
    gravity: float = 9.80665,
    steps: int = 2000,
    sample_count: int = 0,
) -> Dict[str, Any]:
    """Integrate falling-chain scale force over ``steps`` uniform midpoint intervals."""
    m = _finite_pos(mass_kg, "mass_kg")
    length = _finite_pos(length_m, "length_m")
    g = _finite_pos(gravity, "gravity")
    if type(steps) is not int or steps < 10:
        raise ValueError("steps must be an integer >= 10")
    if type(sample_count) is not int or sample_count < 0:
        raise ValueError("sample_count must be a nonnegative integer")

    lam = m / length
    t_end = math.sqrt((2.0 * length) / g)
    dt = t_end / steps

    landed_mass = 0.0
    total_impulse = 0.0
    peak_force_n = 0.0
    samples: List[Dict[str, float]] = []
    stride = max(1, steps // sample_count) if sample_count > 0 else 0

    for k in range(1, steps + 1):
        t_mid = (k - 0.5) * dt
        v_mid = g * t_mid
        dm = lam * v_mid * dt
        # Midpoint landed mass aligns static weight with t_mid for O(dt^2) impulse accuracy
        landed_mid = landed_mass + 0.5 * dm
        f_static = landed_mid * g
        landed_mass += dm
        f_impulse = (v_mid * dm) / dt
        f_total = f_static + f_impulse
        peak_force_n = max(peak_force_n, f_total)
        total_impulse += f_total * dt

        if stride and (k % stride == 0 or k == steps):
            frac = (t_mid / t_end) ** 2
            samples.append({
                "time_mid_s": t_mid,
                "fallen_fraction": frac,
                "static_mass_kg": landed_mid,
                "impulse_mass_kg": f_impulse / g,
                "scale_mass_kg": f_total / g,
                "effective_coeff": (f_total / (m * g * frac)) if frac > 0.0 else 0.0,
            })

    expected_impulse = m * g * t_end
    rel_impulse_err = abs(total_impulse - expected_impulse) / expected_impulse
    rel_mass_err = abs(landed_mass - m) / m
    return {
        "fall_duration_s": t_end,
        "peak_scale_mass_kg": peak_force_n / g,
        "mean_scale_mass_kg": total_impulse / (g * t_end),
        "rel_impulse_err": rel_impulse_err,
        "rel_mass_err": rel_mass_err,
        "samples": samples,
    }
