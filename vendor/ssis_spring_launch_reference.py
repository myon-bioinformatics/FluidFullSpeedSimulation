"""Independent analytic reference for a spring-launched projectile (stdlib only).

Computes closed-form launch speed, acceleration/flight/total times, horizontal range, and optimal
launch angle for a mass launched from an inclined compressed spring under
uniform gravity. Coordinates/lengths are metres, mass kilograms, spring
stiffness N/m, time seconds, and gravity metres per second squared.

The functions do not run, fit, or validate a particular simulation engine.
"""

from __future__ import annotations

import math

from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.math_primitives import quadratic_largest_nonneg_root
from ssislib.vacuum_validation import _finite


def analytic_launch(
    theta_deg: float,
    *,
    mass_kg: float = 1.0,
    spring_k: float = 200.0,
    compression_m: float = 0.25,
    natural_length_m: float = 0.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
) -> dict[str, float]:
    """Return closed-form projectile quantities for launch angle ``theta_deg``.

    ``theta_deg`` must lie strictly inside ``(0, 90)``. If the stored elastic
    energy is insufficient to lift the mass along the compressed spring
    distance ``compression_m * sin(theta)``, speed, all three times, and
    range are returned as ``0.0`` (no successful launch).
    ``acceleration_time_s`` runs from rest to spring release; ``flight_time_s``
    runs from release to landing; ``total_time_s`` is their sum. Range is
    measured horizontally from the release point, not the compressed position.
    """
    angle = _finite(theta_deg, "theta_deg", positive=True)
    if angle >= 90.0:
        raise ValueError("theta_deg must be strictly between 0 and 90")
    mass = _finite(mass_kg, "mass_kg", positive=True)
    k = _finite(spring_k, "spring_k", positive=True)
    d = _finite(compression_m, "compression_m", positive=True)
    l0 = _finite(natural_length_m, "natural_length_m", nonnegative=True)
    g = _finite(gravity, "gravity", positive=True)

    theta = math.radians(angle)
    sin_t = math.sin(theta)
    cos_t = math.cos(theta)
    e0 = 0.5 * k * d * d
    v0_sq = (2.0 * e0) / mass - 2.0 * g * d * sin_t
    h0 = l0 * sin_t
    if v0_sq <= 0.0:
        return {
            "theta_deg": angle,
            "e0_j": e0,
            "v0_mps": 0.0,
            "acceleration_time_s": 0.0,
            "flight_time_s": 0.0,
            "total_time_s": 0.0,
            "range_m": 0.0,
            "launch_height_m": h0,
        }
    v0 = math.sqrt(v0_sq)
    # s(t) = A * (1 - cos(omega*t)), with A the gravity-shifted amplitude.
    amplitude = d - mass * g * sin_t / k
    omega = math.sqrt(k / mass)
    t_acceleration = 2.0 * math.asin(math.sqrt(min(1.0, d / (2.0 * amplitude)))) / omega
    vx = v0 * cos_t
    vy = v0 * sin_t
    t_flight = quadratic_largest_nonneg_root(0.5 * g, -vy, -h0)
    rng = vx * t_flight
    return {
        "theta_deg": angle,
        "e0_j": e0,
        "v0_mps": v0,
        "acceleration_time_s": t_acceleration,
        "flight_time_s": t_flight,
        "total_time_s": t_acceleration + t_flight,
        "range_m": rng,
        "launch_height_m": h0,
    }


def find_analytic_optimum(
    *,
    mass_kg: float = 1.0,
    spring_k: float = 200.0,
    compression_m: float = 0.25,
    natural_length_m: float = 0.0,
    gravity: float = STANDARD_GRAVITY_MPS2,
    step_deg: float = 0.05,
) -> dict[str, float]:
    """Grid-search the maximizing launch angle over ``(0, 90)`` degrees."""
    step = _finite(step_deg, "step_deg", positive=True)
    if step >= 45.0:
        raise ValueError("step_deg must be smaller than 45")
    best: dict[str, float] | None = None
    n = int(math.floor(90.0 / step))
    for i in range(1, n):
        deg = i * step
        if deg >= 90.0:
            break
        res = analytic_launch(
            deg,
            mass_kg=mass_kg,
            spring_k=spring_k,
            compression_m=compression_m,
            natural_length_m=natural_length_m,
            gravity=gravity,
        )
        if best is None or res["range_m"] > best["range_m"]:
            best = res
    assert best is not None
    return best
