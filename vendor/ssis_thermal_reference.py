"""Ideal thermodynamic reference calculations (stdlib only).

Extracted from FluidFullSpeedSimulation at
7e6d29a3c159257451262d025bd87475bab24ed8.
Copyright (c) 2026 myon. SPDX-License-Identifier: MIT
See LICENSE.ffss-MIT. Temperatures at the public boundary are Celsius.
"""
import math


def _celsius(value):
    if type(value) not in (int, float):
        raise ValueError("temperature must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError("temperature must be a finite real number") from error
    if not math.isfinite(value) or value <= -273.15:
        raise ValueError("temperature must exceed absolute zero")
    return value


def _reservoirs(cold_c, hot_c):
    cold_c, hot_c = _celsius(cold_c), _celsius(hot_c)
    if cold_c > hot_c:
        raise ValueError("cold reservoir must not exceed hot reservoir")
    cold_k, hot_k = cold_c + 273.15, hot_c + 273.15
    # Use the original temperature difference to avoid cancellation after
    # conversion to Kelvin and when the ratio rounds to one.
    efficiency = (hot_c - cold_c) / hot_k
    if cold_c != hot_c and efficiency == 0.0:
        raise ValueError("temperature difference is not representable as efficiency")
    return cold_k, hot_k, efficiency


def carnot_efficiency(cold_c, hot_c):
    """Reversible heat-engine efficiency, between two ideal reservoirs."""
    return _reservoirs(cold_c, hot_c)[2]


def curzon_ahlborn_efficiency(cold_c, hot_c):
    """Maximum-power efficiency in the endoreversible Newtonian-transfer model.

    This is not a universal upper bound for real heat engines.
    """
    cold_k, hot_k, eta = _reservoirs(cold_c, hot_c)
    # Rationalization of 1 - sqrt(Tc/Th).
    result = eta / (1.0 + math.sqrt(cold_k / hot_k))
    if eta > 0.0 and result == 0.0:
        raise ValueError("maximum-power efficiency is not representable")
    return result


def carnot_heating_cop(cold_c, hot_c):
    """Reversible heating COP Q_hot/W; equal reservoirs are singular."""
    eta = carnot_efficiency(cold_c, hot_c)
    if eta == 0.0:
        raise ValueError("heating COP requires a positive temperature difference")
    result = 1.0 / eta
    if not math.isfinite(result):
        raise ValueError("heating COP is not representable")
    return result
