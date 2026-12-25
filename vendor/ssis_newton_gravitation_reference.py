"""Independent Newtonian point-mass gravitation closed-form reference (stdlib only).

SI units: kilogram (kg), metre (m), newton (N), metre per second squared
(m/s²), joule (J), joule per kilogram (J/kg). The gravitational constant
``G`` is reused from ``exam_science_common.G_GRAV``.

Circular and escape speeds stay in ``orbital_speed_reference``. Keplerian
orbital elements stay in ``kepler_orbit_reference``. This module does not
recompute those quantities.

Sign conventions
----------------
- Pair force ``F = G m1 m2 / r²`` is the positive magnitude of the mutual
  attraction. Masses and separation are positive.
- Field magnitude ``g = G M / r²`` is positive. It is the acceleration
  magnitude of a test mass toward the source.
- Potential ``Φ = −G M / r`` is negative for a positive mass and is zero at
  infinity.
- Pair energy ``U = −G m1 m2 / r`` is the potential energy of the two masses,
  zero at infinite separation. It equals ``m2 Φ`` for source mass ``m1``.
- Binding energy ``G m1 m2 / r`` is the positive work needed to separate the
  pair to infinity.
"""

from __future__ import annotations

from ssislib.exam_science_common import G_GRAV
from ssislib.vacuum_validation import _finite

__all__ = (
    "newton_gravitational_binding_energy",
    "newton_gravitational_field",
    "newton_gravitational_force",
    "newton_gravitational_pair_energy",
    "newton_gravitational_potential",
)


def newton_gravitational_force(
    mass1_kg: float,
    mass2_kg: float,
    separation_m: float,
    g_grav: float = G_GRAV,
) -> float:
    """Return the positive attraction magnitude ``F = G m1 m2 / r²`` [N]."""
    mass1 = _finite(mass1_kg, "mass1_kg", positive=True)
    mass2 = _finite(mass2_kg, "mass2_kg", positive=True)
    radius = _finite(separation_m, "separation_m", positive=True)
    grav = _finite(g_grav, "g_grav", positive=True)
    force = grav * mass1 * mass2 / (radius * radius)
    return _finite(force, "newton_gravitational_force")


def newton_gravitational_field(
    mass_kg: float,
    radius_m: float,
    g_grav: float = G_GRAV,
) -> float:
    """Return the gravitational field magnitude ``g = G M / r²`` [m/s²]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    radius = _finite(radius_m, "radius_m", positive=True)
    grav = _finite(g_grav, "g_grav", positive=True)
    field = grav * mass / (radius * radius)
    return _finite(field, "newton_gravitational_field")


def newton_gravitational_potential(
    mass_kg: float,
    radius_m: float,
    g_grav: float = G_GRAV,
) -> float:
    """Return the gravitational potential ``Φ = −G M / r`` [J/kg], zero at infinity."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    radius = _finite(radius_m, "radius_m", positive=True)
    grav = _finite(g_grav, "g_grav", positive=True)
    potential = -grav * mass / radius
    return _finite(potential, "newton_gravitational_potential")


def newton_gravitational_pair_energy(
    mass1_kg: float,
    mass2_kg: float,
    separation_m: float,
    g_grav: float = G_GRAV,
) -> float:
    """Return pair potential energy ``U = −G m1 m2 / r`` [J], zero at infinity."""
    mass1 = _finite(mass1_kg, "mass1_kg", positive=True)
    mass2 = _finite(mass2_kg, "mass2_kg", positive=True)
    radius = _finite(separation_m, "separation_m", positive=True)
    grav = _finite(g_grav, "g_grav", positive=True)
    energy = -grav * mass1 * mass2 / radius
    return _finite(energy, "newton_gravitational_pair_energy")


def newton_gravitational_binding_energy(
    mass1_kg: float,
    mass2_kg: float,
    separation_m: float,
    g_grav: float = G_GRAV,
) -> float:
    """Return the positive binding energy ``G m1 m2 / r`` [J]."""
    energy = -newton_gravitational_pair_energy(mass1_kg, mass2_kg, separation_m, g_grav)
    return _finite(energy, "newton_gravitational_binding_energy")
