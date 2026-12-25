"""Independent circular-orbit and escape-speed closed-form reference (stdlib only).

SI units: kilogram (kg), metre (m), metre per second (m/s), joule (J). The
gravitational constant is reused from ``exam_science_common.G_GRAV``.

Newton's point-mass force, field, potential, and pair energy stay in
``newton_gravitation_reference``. Translational kinetic energy stays in
``work_energy_reference``. Bound Kepler elements stay in
``kepler_orbit_reference``. The exam solver ``planetary_escape_orbit`` calls
this module.

Sign conventions
----------------
- Central mass and radius are positive.
- Circular speed ``v = sqrt(G M / r)``.
- Escape speed ``v = sqrt(2 G M / r)``, which is ``sqrt(2)`` times the
  circular speed at the same radius.
- Circular kinetic energy is ``(1/2) m v²``. Circular potential energy is the
  pair energy ``−G M m / r``. Circular total energy is ``−G M m / (2 r)``.
- Escape from radius ``r`` to infinity needs kinetic energy ``G M m / r``.
"""

from __future__ import annotations

import math

from ssislib.exam_science_common import G_GRAV
from ssislib.newton_gravitation_reference import newton_gravitational_pair_energy
from ssislib.vacuum_validation import _finite
from ssislib.work_energy_reference import kinetic_energy

__all__ = (
    "circular_orbit_kinetic_energy",
    "circular_orbit_potential_energy",
    "circular_orbit_speed",
    "circular_orbit_total_energy",
    "escape_kinetic_energy",
    "escape_speed",
)


def circular_orbit_speed(
    central_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return circular orbital speed ``sqrt(G M / r)`` [m/s]."""
    mass = _finite(central_mass_kg, "central_mass_kg", positive=True)
    radius = _finite(radius_m, "radius_m", positive=True)
    constant = _finite(gravitational_constant, "gravitational_constant", positive=True)
    return _finite(math.sqrt(constant * mass / radius), "circular_orbit_speed")


def escape_speed(
    central_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return escape speed ``sqrt(2 G M / r)`` [m/s]."""
    circular = circular_orbit_speed(central_mass_kg, radius_m, gravitational_constant)
    return _finite(math.sqrt(2.0) * circular, "escape_speed")


def circular_orbit_kinetic_energy(
    central_mass_kg: float,
    orbiter_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return circular-orbit kinetic energy ``(1/2) m v²`` [J]."""
    speed = circular_orbit_speed(central_mass_kg, radius_m, gravitational_constant)
    return kinetic_energy(orbiter_mass_kg, speed)


def circular_orbit_potential_energy(
    central_mass_kg: float,
    orbiter_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return circular-orbit potential energy ``−G M m / r`` [J]."""
    return newton_gravitational_pair_energy(
        central_mass_kg,
        orbiter_mass_kg,
        radius_m,
        gravitational_constant,
    )


def circular_orbit_total_energy(
    central_mass_kg: float,
    orbiter_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return circular-orbit mechanical energy ``−G M m / (2 r)`` [J]."""
    kinetic = circular_orbit_kinetic_energy(
        central_mass_kg, orbiter_mass_kg, radius_m, gravitational_constant
    )
    potential = circular_orbit_potential_energy(
        central_mass_kg, orbiter_mass_kg, radius_m, gravitational_constant
    )
    return _finite(kinetic + potential, "circular_orbit_total_energy")


def escape_kinetic_energy(
    central_mass_kg: float,
    orbiter_mass_kg: float,
    radius_m: float,
    gravitational_constant: float = G_GRAV,
) -> float:
    """Return the kinetic energy ``G M m / r`` [J] needed to escape to infinity."""
    speed = escape_speed(central_mass_kg, radius_m, gravitational_constant)
    return kinetic_energy(orbiter_mass_kg, speed)
