"""Independent resistivity closed-form reference (stdlib only).

SI units: ohm metre (Ω m), metre (m), square metre (m²), ohm (Ω).

Ohm's law itself stays in ``circuit_law_reference``. This module exposes the
material relation ``R = ρ L / A``.

Sign conventions
----------------
- Resistivity ``ρ > 0``, length ``L > 0``, area ``A > 0``.
- Resistance increases with length and decreases with area.
"""

from __future__ import annotations

from ssislib.vacuum_validation import _finite

__all__ = (
    "resistance_from_resistivity",
    "resistivity_from_resistance",
)


def resistance_from_resistivity(
    resistivity_ohm_m: float,
    length_m: float,
    area_m2: float,
) -> float:
    """Return resistance ``R = ρ L / A`` [Ω]."""
    resistivity = _finite(resistivity_ohm_m, "resistivity_ohm_m", positive=True)
    length = _finite(length_m, "length_m", positive=True)
    area = _finite(area_m2, "area_m2", positive=True)
    return _finite(resistivity * length / area, "resistance_from_resistivity")


def resistivity_from_resistance(
    resistance_ohm: float,
    length_m: float,
    area_m2: float,
) -> float:
    """Return resistivity ``ρ = R A / L`` [Ω m]."""
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    length = _finite(length_m, "length_m", positive=True)
    area = _finite(area_m2, "area_m2", positive=True)
    return _finite(resistance * area / length, "resistivity_from_resistance")
