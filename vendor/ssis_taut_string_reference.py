"""Closed-form taut-string impulse for two balls joined by a light string (stdlib only).

2016 University of Tokyo physics I–II: upper mass ``m``, lower mass ``3m``.
Just before the string snaps taut the upper velocity is ``v1`` and the lower
velocity is ``0``. The exam conserves momentum and mechanical energy across
the impulse, giving ``u1 = -v1/2`` and ``u2 = v1/2``. The same post-impulse
velocities follow from a 1D elastic collision with restitution ``1``.

Sign convention (1D): positive is the direction of ``v1`` just before the
string becomes taut. Body 1 is the upper ball, body 2 the lower ball. The
string can go taut only while the balls are separating (``v1 > v2``). After
an elastic impulse the relative velocity reverses, so the balls approach and
the string goes slack.

``taut_impulse_elastic`` solves the momentum–energy quadratic and keeps the
root whose relative velocity reverses. ``taut_impulse_via_collision`` maps
that separating event onto ``collision_primitives.collide_spheres`` with
``restitution=1.0`` along the string axis: computational positions put body 1
at ``0`` and body 2 at ``1``, so the default contact normal ``+1`` treats
physical separation ``v1 > v2`` as the collision-approach condition. After
the impulse the computational pair separates, which is the dual of the
physical approach that slacks the string.

Discrete still sims belong in FluidFullSpeedSimulation; math proposition
judging belongs in Aoi.
"""

from __future__ import annotations

import math

from ssislib.collision_primitives import collide_spheres
from ssislib.vacuum_validation import _finite

__all__ = (
    "center_of_mass_velocity",
    "string_slacks_after",
    "taut_impulse_elastic",
    "taut_impulse_via_collision",
)


def _masses(mass1: object, mass2: object) -> tuple[float, float]:
    return (
        _finite(mass1, "mass1", positive=True),
        _finite(mass2, "mass2", positive=True),
    )


def _kinetic_energy(v1: float, v2: float, mass1: float, mass2: float) -> float:
    return 0.5 * mass1 * v1 * v1 + 0.5 * mass2 * v2 * v2


def _require_separating(v1: float, v2: float) -> None:
    if v1 <= v2:
        raise ValueError("balls must be separating along the string (v1 > v2)")


def _quadratic_roots(a: float, b: float, c: float) -> tuple[float, float]:
    disc = b * b - 4.0 * a * c
    scale = max(1.0, b * b, abs(4.0 * a * c))
    if disc < 0.0:
        if disc > -1e-12 * scale:
            disc = 0.0
        else:
            raise ValueError("momentum-energy quadratic has no real roots")
    sqrt_disc = math.sqrt(disc)
    # Citardauq form: avoids cancellation in -b ± sqrt(disc).
    q = -0.5 * (b + math.copysign(sqrt_disc, b if b != 0.0 else 1.0))
    if q == 0.0:
        root = -0.5 * b / a
        return root, root
    return q / a, c / q


def _impulse_state(
    v1: float,
    v2: float,
    u1: float,
    u2: float,
    *,
    mass1: float,
    mass2: float,
    impulse: float,
) -> dict[str, float]:
    return {
        "u1": u1,
        "u2": u2,
        "impulse": impulse,
        "kinetic_energy_before": _kinetic_energy(v1, v2, mass1, mass2),
        "kinetic_energy_after": _kinetic_energy(u1, u2, mass1, mass2),
        "center_of_mass_velocity_before": center_of_mass_velocity(
            v1, v2, mass1=mass1, mass2=mass2
        ),
        "center_of_mass_velocity_after": center_of_mass_velocity(
            u1, u2, mass1=mass1, mass2=mass2
        ),
    }


def center_of_mass_velocity(
    v1: float,
    v2: float,
    *,
    mass1: float,
    mass2: float,
) -> float:
    """Return ``(mass1 * v1 + mass2 * v2) / (mass1 + mass2)``."""
    vel1 = _finite(v1, "v1")
    vel2 = _finite(v2, "v2")
    m1, m2 = _masses(mass1, mass2)
    return (m1 * vel1 + m2 * vel2) / (m1 + m2)


def taut_impulse_elastic(
    v1: float,
    v2: float = 0.0,
    *,
    mass1: float = 1.0,
    mass2: float = 3.0,
) -> dict[str, float]:
    """Solve the taut-string impulse from momentum and energy conservation.

    Substituting momentum into energy yields a quadratic in ``u1``. One root
    is the incoming state (no impulse). The other reverses relative velocity,
    matching restitution ``1``. Defaults ``mass1=1``, ``mass2=3`` match the
    2016 Todai masses.
    """
    vel1 = _finite(v1, "v1")
    vel2 = _finite(v2, "v2")
    m1, m2 = _masses(mass1, mass2)
    _require_separating(vel1, vel2)

    momentum = m1 * vel1 + m2 * vel2
    twice_ke = m1 * vel1 * vel1 + m2 * vel2 * vel2
    # m1 u1 + m2 u2 = P and m1 u1^2 + m2 u2^2 = 2K give
    # m1 (m1 + m2) u1^2 - 2 P m1 u1 + (P^2 - 2 K m2) = 0.
    a = m1 * (m1 + m2)
    b = -2.0 * momentum * m1
    c = momentum * momentum - twice_ke * m2
    rel_before = vel1 - vel2

    chosen: tuple[float, float] | None = None
    for root in _quadratic_roots(a, b, c):
        u1 = root
        u2 = (momentum - m1 * u1) / m2
        if rel_before * (u1 - u2) < 0.0:
            chosen = (u1, u2)
            break
    if chosen is None:
        raise ValueError("no momentum-energy root reverses relative velocity")
    u1, u2 = chosen
    return _impulse_state(
        vel1,
        vel2,
        u1,
        u2,
        mass1=m1,
        mass2=m2,
        impulse=m1 * (u1 - vel1),
    )


def taut_impulse_via_collision(
    v1: float,
    v2: float = 0.0,
    *,
    mass1: float = 1.0,
    mass2: float = 3.0,
) -> dict[str, float]:
    """Return the taut-string impulse via ``collide_spheres(..., restitution=1.0)``.

    Positive axis: direction of ``v1`` just before taut. Body 1 (upper) sits
    at computational position ``0`` with velocity ``v1``; body 2 (lower) sits
    at ``1`` with velocity ``v2``. Separation ``v1 > v2`` is then the
    collision-approach condition along the string axis. The elastic impulse
    matches ``taut_impulse_elastic`` for this geometry.
    """
    vel1 = _finite(v1, "v1")
    vel2 = _finite(v2, "v2")
    m1, m2 = _masses(mass1, mass2)
    _require_separating(vel1, vel2)

    hit = collide_spheres(
        (0.0,),
        (vel1,),
        m1,
        (1.0,),
        (vel2,),
        m2,
        restitution=1.0,
        normal=(1.0,),
    )
    if not hit["collided"]:
        raise ValueError("collide_spheres did not resolve the taut-string impulse")
    u1 = hit["vel1_after"][0]
    u2 = hit["vel2_after"][0]
    return {
        "u1": u1,
        "u2": u2,
        "impulse": hit["impulse_on_1"][0],
        "kinetic_energy_before": hit["kinetic_energy_before"],
        "kinetic_energy_after": hit["kinetic_energy_after"],
        "center_of_mass_velocity_before": center_of_mass_velocity(
            vel1, vel2, mass1=m1, mass2=m2
        ),
        "center_of_mass_velocity_after": center_of_mass_velocity(
            u1, u2, mass1=m1, mass2=m2
        ),
    }


def string_slacks_after(u1: float, u2: float) -> bool:
    """Return True when the balls approach after the impulse.

    With positive in the pre-taut ``v1`` direction, approach means the upper
    ball moves downward relative to the lower ball, so ``u1 < u2`` and the
    separation decreases.
    """
    vel1 = _finite(u1, "u1")
    vel2 = _finite(u2, "u2")
    return vel1 < vel2
