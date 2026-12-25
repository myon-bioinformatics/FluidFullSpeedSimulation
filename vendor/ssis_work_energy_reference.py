"""Independent mechanical work and energy closed-form reference (stdlib only).

SI units: kilogram (kg), metre per second (m/s), metre (m), newton (N),
joule (J), watt (W), radian (rad). Standard gravity is reused from
``archimedes_buoyancy_reference.STANDARD_GRAVITY_MPS2``.

Hooke elastic energy stays in ``hooke_law_reference``. Collision kinetic
energy stays inside the collision primitives. This module exposes the
particle work-energy relations.

Sign conventions
----------------
- Kinetic energy ``K = (1/2) m v²`` uses speed magnitude ``|v|``.
- Gravitational potential ``U = m g h`` uses signed height ``h``.
- Work ``W = F d cos θ`` uses the angle between force and displacement.
- Power ``P = F v cos θ`` uses the angle between force and velocity.
"""

from __future__ import annotations

import math

from ssislib.archimedes_buoyancy_reference import STANDARD_GRAVITY_MPS2
from ssislib.vacuum_validation import _finite

__all__ = (
    "gravitational_potential_energy",
    "kinetic_energy",
    "mechanical_power",
    "work_constant_force",
)


def kinetic_energy(mass_kg: float, speed_mps: float) -> float:
    """Return kinetic energy ``K = (1/2) m v²`` [J]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    speed = _finite(speed_mps, "speed_mps")
    return _finite(0.5 * mass * speed * speed, "kinetic_energy")


def gravitational_potential_energy(
    mass_kg: float,
    height_m: float,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return gravitational potential energy ``U = m g h`` [J]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    height = _finite(height_m, "height_m")
    gravity = _finite(gravity_mps2, "gravity_mps2", positive=True)
    return _finite(mass * gravity * height, "gravitational_potential_energy")


def work_constant_force(
    force_n: float,
    displacement_m: float,
    angle_rad: float,
) -> float:
    """Return work ``W = F d cos θ`` [J] for a constant force."""
    force = _finite(force_n, "force_n")
    displacement = _finite(displacement_m, "displacement_m")
    angle = _finite(angle_rad, "angle_rad")
    return _finite(force * displacement * math.cos(angle), "work_constant_force")


def mechanical_power(
    force_n: float,
    speed_mps: float,
    angle_rad: float,
) -> float:
    """Return power ``P = F v cos θ`` [W]."""
    force = _finite(force_n, "force_n")
    speed = _finite(speed_mps, "speed_mps")
    angle = _finite(angle_rad, "angle_rad")
    return _finite(force * speed * math.cos(angle), "mechanical_power")
