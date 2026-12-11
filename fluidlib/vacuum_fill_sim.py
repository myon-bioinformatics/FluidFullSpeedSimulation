"""Unsteady open-system enthalpy inflow simulation into an adiabatic vacuum tank (stdlib only).

Integrates molar inflow dn and incoming enthalpy flow h_in * dn = C_p * T_in * dn
over discrete steps until tank pressure equilibrates toward ambient P_env,
tracking tank temperature T(t) = U(t) / (C_v * n(t)), enthalpy conservation,
and optional intermediate-time samples.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List


def _finite_pos(value: Any, name: str) -> float:
    if type(value) not in (int, float) or not math.isfinite(float(value)) or float(value) <= 0.0:
        raise ValueError(f"{name} must be a finite positive number")
    return float(value)


def simulate_vacuum_fill(
    temp_in_k: float,
    *,
    gamma: float = 1.4,
    tau_s: float = 1.0,
    dt_s: float = 0.05,
    steps: int = 120,
    sample_count: int = 0,
) -> Dict[str, Any]:
    """Simulate unsteady filling of a unit-volume evacuated adiabatic tank."""
    t_in = _finite_pos(temp_in_k, "temp_in_k")
    gam = _finite_pos(gamma, "gamma")
    if gam <= 1.0:
        raise ValueError("gamma must be strictly greater than 1.0")
    tau = _finite_pos(tau_s, "tau_s")
    dt = _finite_pos(dt_s, "dt_s")
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")
    if type(sample_count) is not int or sample_count < 0:
        raise ValueError("sample_count must be a nonnegative integer")

    c_v = 1.0 / (gam - 1.0)
    c_p = gam / (gam - 1.0)
    h_in = c_p * t_in
    p_env = 1.0

    n = 0.0
    u = 0.0
    max_rel_enthalpy_err = 0.0
    alpha = min(1.0, dt / tau)
    samples: List[Dict[str, float]] = []
    stride = max(1, steps // sample_count) if sample_count > 0 else 0

    for k in range(1, steps + 1):
        p_tank = u / c_v
        dp = max(0.0, p_env - p_tank)
        dn = (dp / h_in) * alpha * c_v
        if dn <= 0.0:
            break
        n += dn
        u += h_in * dn
        rel_err = abs(u - h_in * n) / max(u, 1e-18)
        max_rel_enthalpy_err = max(max_rel_enthalpy_err, rel_err)
        if stride and (k % stride == 0 or k == steps):
            samples.append({
                "time_s": k * dt,
                "pressure_ratio": (u / c_v) / p_env,
                "temp_k": u / (c_v * n),
                "moles_norm": n,
            })

    t_final = u / (c_v * n) if n > 0.0 else 0.0
    p_final = u / c_v
    return {
        "temp_final_k": t_final,
        "pressure_ratio": p_final / p_env,
        "moles_norm": n,
        "max_rel_enthalpy_err": max_rel_enthalpy_err,
        "samples": samples,
    }
