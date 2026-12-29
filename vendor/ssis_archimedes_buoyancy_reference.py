"""Independent Archimedes buoyancy closed-form reference (stdlib only).

SI units: kilogram per cubic metre (kg/m³), cubic metre (m³), metre per
second squared (m/s²), newton (N), kilogram (kg). Standard gravity may be
passed as ``g``; the default is ``9.80665``.

Stokes settling already uses buoyancy together with viscous drag and is not
overloaded here.

Sign conventions
----------------
- Buoyant force ``F_b = ρ_fluid V_displaced g`` is positive upward.
- Apparent weight ``W_app = m g − F_b``. Positive apparent weight is
  downward. A fully immersed object lighter than the displaced fluid has
  negative apparent weight.
- Floating equilibrium: if ``ρ_object < ρ_fluid``, the submerged fraction is
  ``ρ_object / ρ_fluid``. If ``ρ_object ≥ ρ_fluid``, the object does not
  float at the surface (equal density is neutrally buoyant and fully
  submerged, not a partial-float equilibrium).
"""

from __future__ import annotations

from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.vacuum_validation import _finite

__all__ = (
    "STANDARD_GRAVITY_MPS2",
    "apparent_weight",
    "buoyant_force",
    "floating_equilibrium",
)


def buoyant_force(
    fluid_density_kg_m3: float,
    displaced_volume_m3: float,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return buoyant force ``F_b = ρ_fluid V_displaced g`` [N], positive upward."""
    density = _finite(fluid_density_kg_m3, "fluid_density_kg_m3", positive=True)
    volume = _finite(displaced_volume_m3, "displaced_volume_m3", nonnegative=True)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    return _finite(density * volume * gravity, "buoyant_force")


def apparent_weight(
    mass_kg: float,
    fluid_density_kg_m3: float,
    displaced_volume_m3: float,
    g_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return apparent weight ``m g − F_b`` [N], positive downward."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    buoyancy = buoyant_force(fluid_density_kg_m3, displaced_volume_m3, gravity)
    return _finite(mass * gravity - buoyancy, "apparent_weight")


def floating_equilibrium(
    object_density_kg_m3: float,
    fluid_density_kg_m3: float,
) -> dict[str, float | bool | None]:
    """Return floating status and submerged fraction ``ρ_object / ρ_fluid``.

    An object floats with a partial submerged fraction only when it is less
    dense than the fluid. Otherwise ``floats`` is false and
    ``submerged_fraction`` is ``None``.
    """
    object_density = _finite(object_density_kg_m3, "object_density_kg_m3", positive=True)
    fluid_density = _finite(fluid_density_kg_m3, "fluid_density_kg_m3", positive=True)
    if object_density < fluid_density:
        fraction = object_density / fluid_density
        return {
            "floats": True,
            "submerged_fraction": _finite(fraction, "submerged_fraction"),
            "object_density_kg_m3": object_density,
            "fluid_density_kg_m3": fluid_density,
        }
    return {
        "floats": False,
        "submerged_fraction": None,
        "object_density_kg_m3": object_density,
        "fluid_density_kg_m3": fluid_density,
    }
