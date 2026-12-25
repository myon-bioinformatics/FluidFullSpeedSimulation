"""Independent closed-form circuit-law reference (stdlib only).

SI units: volt (V), ampere (A), ohm (Ω), second (s), watt (W), joule (J).
This module exposes Ohm's law, series and parallel resistance of positive
resistors, junction/loop residuals, electric power, and the corresponding
energy at constant current or voltage.

It is not a network solver, field solver, or SPICE engine. Wheatstone balance
already lives in ``wheatstone_bridge_reference`` and the exam catalog. Aoi
``research/kirchhoff-linear`` owns Kirchhoff linear-algebra identities on a
tiny network, Wheatstone, the op-amp limit, and the RC ODE.

Sign conventions
----------------
- Ohm: ``V = I R``. Signed current and voltage share the passive-sign
  convention on a positive resistance: positive current enters the positive
  voltage terminal.
- KCL residual: sum of signed currents into a junction. A conserved junction
  has residual 0. Current into the junction is positive.
- KVL residual: sum of signed voltage rises around a directed loop. A
  conserved loop has residual 0. A voltage rise in the loop direction is
  positive.
- Electric power ``P = V I`` uses the same passive-sign convention. On a
  positive resistance the power is nonnegative when voltage and current
  share that convention: ``P = I² R = V² / R``.
- Electrical energy ``E = V I t`` and resistor heat ``Q = I² R t = V² t / R``
  use a nonnegative duration.
"""

from __future__ import annotations

import math

from ssislib.vacuum_validation import _finite

__all__ = (
    "electric_energy",
    "electric_power",
    "electric_power_from_current",
    "electric_power_from_voltage",
    "joule_heat_energy",
    "joule_heat_from_voltage",
    "kcl_residual",
    "kvl_residual",
    "ohm_current",
    "ohm_resistance",
    "ohm_voltage",
    "parallel_resistance",
    "series_resistance",
)


def _positive_resistances(resistances_ohm, name: str) -> tuple[float, ...]:
    if type(resistances_ohm) not in (list, tuple) or not resistances_ohm:
        raise ValueError(f"{name} must be a nonempty list or tuple")
    return tuple(
        _finite(value, f"{name}[{index}]", positive=True)
        for index, value in enumerate(resistances_ohm)
    )


def _signed_terms(values, name: str) -> tuple[float, ...]:
    if type(values) not in (list, tuple) or not values:
        raise ValueError(f"{name} must be a nonempty list or tuple")
    return tuple(_finite(value, f"{name}[{index}]") for index, value in enumerate(values))


def ohm_voltage(current_a: float, resistance_ohm: float) -> float:
    """Return Ohm voltage ``V = I R`` [V]."""
    current = _finite(current_a, "current_a")
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    return _finite(current * resistance, "ohm_voltage")


def ohm_current(voltage_v: float, resistance_ohm: float) -> float:
    """Return Ohm current ``I = V / R`` [A]."""
    voltage = _finite(voltage_v, "voltage_v")
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    return _finite(voltage / resistance, "ohm_current")


def ohm_resistance(voltage_v: float, current_a: float) -> float:
    """Return Ohm resistance ``R = V / I`` [Ω] for nonzero current."""
    voltage = _finite(voltage_v, "voltage_v")
    current = _finite(current_a, "current_a")
    if current == 0.0:
        raise ValueError("current_a must be nonzero")
    resistance = voltage / current
    if resistance <= 0.0:
        raise ValueError("voltage_v / current_a must be a positive resistance")
    return _finite(resistance, "ohm_resistance")


def series_resistance(resistances_ohm) -> float:
    """Return series resistance as the sum of positive resistances [Ω]."""
    values = _positive_resistances(resistances_ohm, "resistances_ohm")
    return _finite(math.fsum(values), "series_resistance")


def parallel_resistance(resistances_ohm) -> float:
    """Return parallel resistance ``1 / Σ(1/R_i)`` for positive resistances [Ω]."""
    values = _positive_resistances(resistances_ohm, "resistances_ohm")
    conductance = math.fsum(1.0 / value for value in values)
    return _finite(1.0 / conductance, "parallel_resistance")


def kcl_residual(currents_into_junction_a) -> float:
    """Return the KCL residual: sum of signed currents into a junction [A]."""
    values = _signed_terms(currents_into_junction_a, "currents_into_junction_a")
    return _finite(math.fsum(values), "kcl_residual")


def kvl_residual(voltage_rises_v) -> float:
    """Return the KVL residual: sum of signed voltage rises around a loop [V]."""
    values = _signed_terms(voltage_rises_v, "voltage_rises_v")
    return _finite(math.fsum(values), "kvl_residual")


def electric_power(voltage_v: float, current_a: float) -> float:
    """Return electric power ``P = V I`` [W]."""
    voltage = _finite(voltage_v, "voltage_v")
    current = _finite(current_a, "current_a")
    return _finite(voltage * current, "electric_power")


def electric_power_from_current(current_a: float, resistance_ohm: float) -> float:
    """Return resistor power ``P = I² R`` [W]."""
    current = _finite(current_a, "current_a")
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    return _finite(current * current * resistance, "electric_power_from_current")


def electric_power_from_voltage(voltage_v: float, resistance_ohm: float) -> float:
    """Return resistor power ``P = V² / R`` [W]."""
    voltage = _finite(voltage_v, "voltage_v")
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    return _finite(voltage * voltage / resistance, "electric_power_from_voltage")


def electric_energy(voltage_v: float, current_a: float, time_s: float) -> float:
    """Return electrical energy ``E = V I t`` [J] at constant voltage and current."""
    power = electric_power(voltage_v, current_a)
    time = _finite(time_s, "time_s", nonnegative=True)
    return _finite(power * time, "electric_energy")


def joule_heat_energy(current_a: float, resistance_ohm: float, time_s: float) -> float:
    """Return resistor heat ``Q = I² R t`` [J]."""
    power = electric_power_from_current(current_a, resistance_ohm)
    time = _finite(time_s, "time_s", nonnegative=True)
    return _finite(power * time, "joule_heat_energy")


def joule_heat_from_voltage(voltage_v: float, resistance_ohm: float, time_s: float) -> float:
    """Return resistor heat ``Q = V² t / R`` [J]."""
    power = electric_power_from_voltage(voltage_v, resistance_ohm)
    time = _finite(time_s, "time_s", nonnegative=True)
    return _finite(power * time, "joule_heat_from_voltage")
