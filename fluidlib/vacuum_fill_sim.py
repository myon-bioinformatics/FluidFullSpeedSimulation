"""Unsteady open-system enthalpy inflow simulation into an adiabatic vacuum tank (stdlib only).

Integrates molar inflow dn and incoming enthalpy flow h_in * dn = C_p * T_in * dn
over discrete steps until tank pressure equilibrates toward ambient P_env,
tracking tank temperature T(t) = U(t) / (C_v * n(t)) and enthalpy conservation.
"""

from __future__ import annotations

from typing import Any, Dict

from .simulation_inputs import validate_finite


def simulate_vacuum_fill(
    temp_in_k: float,
    *,
    gamma: float = 1.4,
    tau_s: float = 1.0,
    dt_s: float = 0.05,
    steps: int = 120,
) -> Dict[str, Any]:
    """Simulate unsteady filling of a unit-volume evacuated adiabatic tank."""
    t_in = validate_finite(temp_in_k, "temp_in_k", positive=True)
    gam = validate_finite(gamma, "gamma", positive=True)
    if gam <= 1.0:
        raise ValueError("gamma must be strictly greater than 1.0")
    tau = validate_finite(tau_s, "tau_s", positive=True)
    dt = validate_finite(dt_s, "dt_s", positive=True)
    if type(steps) is not int or steps < 1:
        raise ValueError("steps must be a positive integer")

    # Dimensionless units: R = 1, V_tank = 1, P_env = 1 -> n_eq = 1 / T_final
    # C_v = 1 / (gamma - 1), C_p = gamma / (gamma - 1)
    c_v = 1.0 / (gam - 1.0)
    c_p = gam / (gam - 1.0)
    h_in = c_p * t_in
    p_env = 1.0

    n = 0.0
    u = 0.0
    max_rel_enthalpy_err = 0.0
    alpha = min(1.0, dt / tau)

    for _ in range(steps):
        p_tank = u / c_v  # Since P * V = n * R * T = U / C_v with R=1, V=1
        dp = max(0.0, p_env - p_tank)
        dn = (dp / h_in) * alpha * c_v
        if dn <= 0.0:
            break
        n += dn
        u += h_in * dn
        rel_err = abs(u - h_in * n) / max(u, 1e-18)
        max_rel_enthalpy_err = max(max_rel_enthalpy_err, rel_err)

    t_final = u / (c_v * n) if n > 0.0 else 0.0
    p_final = u / c_v
    return {
        "temp_final_k": t_final,
        "pressure_ratio": p_final / p_env,
        "moles_norm": n,
        "max_rel_enthalpy_err": max_rel_enthalpy_err,
    }
