"""Closed-form swing pumping by standing and crouching (stdlib only).

A rider is a point mass on a swing of length ``length_m``. Standing shortens
the pivot-to-mass length by ``delta_length_m``. The shortening is fast, so the
force is along the rope and the areal velocity is unchanged:
``length * speed = (length - delta) * speed_after``.

Mechanical energy is conserved while the length is fixed. Standing does work,
so energy is not conserved across the length change. Squatting at a turning
point, where the speed is zero, leaves the angle unchanged and restores the
longer length.

Small swing angles use ``cos θ ≈ 1 − θ²/2``. The exact turning angle keeps
the cosine. Defaults are model parameters for a 10% shortening, not
measurements from a particular video. Discrete still sims belong in
FluidFullSpeedSimulation; math proposition judging belongs in Aoi.
"""

from __future__ import annotations

import math

from ssislib.archimedes_buoyancy_reference import STANDARD_GRAVITY_MPS2
from ssislib.vacuum_validation import _finite

__all__ = (
    "DEFAULT_DELTA_FRACTION",
    "DEFAULT_LENGTH_M",
    "DEFAULT_THETA0_RAD",
    "amplitude_after_cycles",
    "cycles_to_exceed_double",
    "exact_turning_angle",
    "length_ratio",
    "pendulum_speed",
    "shortened_length",
    "small_angle_turning",
    "stand_speed",
    "swing_pump_state",
)

DEFAULT_LENGTH_M = 2.0
DEFAULT_DELTA_FRACTION = 0.1
DEFAULT_THETA0_RAD = 0.15


def _angle(value: float, name: str) -> float:
    theta = _finite(value, name)
    if abs(theta) >= math.pi / 2:
        raise ValueError(f"{name} must stay inside (-pi/2, pi/2)")
    return theta


def shortened_length(length_m: float, delta_length_m: float) -> float:
    """Return ``length − delta``. Delta must be positive and shorter than the length."""
    length = _finite(length_m, "length_m", positive=True)
    delta = _finite(delta_length_m, "delta_length_m", positive=True)
    if delta >= length:
        raise ValueError("delta_length_m must be shorter than length_m")
    return length - delta


def length_ratio(length_m: float, delta_length_m: float) -> float:
    """Return ``length / (length − delta)``."""
    length = _finite(length_m, "length_m", positive=True)
    return length / shortened_length(length, delta_length_m)


def pendulum_speed(
    theta_rad: float,
    theta0_rad: float,
    *,
    length_m: float = DEFAULT_LENGTH_M,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return speed ``sqrt(2 g L (cos θ − cos θ0))`` on a fixed-length swing."""
    theta = _angle(theta_rad, "theta_rad")
    theta0 = _angle(theta0_rad, "theta0_rad")
    if abs(theta) > abs(theta0) + 1e-15:
        raise ValueError("theta_rad must lie between the turning angles")
    length = _finite(length_m, "length_m", positive=True)
    gravity = _finite(gravity_mps2, "gravity_mps2", positive=True)
    gap = math.cos(theta) - math.cos(theta0)
    if gap < 0.0 and gap > -1e-15:
        gap = 0.0
    if gap < 0.0:
        raise ValueError("theta_rad is outside the swing started at theta0_rad")
    return math.sqrt(2.0 * gravity * length * gap)


def stand_speed(speed_mps: float, length_m: float, delta_length_m: float) -> float:
    """Return the speed just after standing: ``v · length / (length − delta)``."""
    speed = _finite(speed_mps, "speed_mps", nonnegative=True)
    return speed * length_ratio(length_m, delta_length_m)


def small_angle_turning(
    theta0_rad: float,
    stand_theta_rad: float,
    *,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float | None = None,
) -> float:
    """Return the small-angle turning angle after one stand.

    ``(θ'')² = (θ')² + (L/(L−ΔL))³ (θ0² − (θ')²)``.
    """
    theta0 = _angle(theta0_rad, "theta0_rad")
    stand = _angle(stand_theta_rad, "stand_theta_rad")
    if abs(stand) > abs(theta0) + 1e-15:
        raise ValueError("stand_theta_rad must lie between the turning angles")
    delta = DEFAULT_DELTA_FRACTION * length_m if delta_length_m is None else delta_length_m
    ratio = length_ratio(length_m, delta)
    squared = stand * stand + (ratio ** 3) * (theta0 * theta0 - stand * stand)
    if squared < 0.0:
        raise ValueError("small-angle turning angle is not real")
    return math.sqrt(squared)


def exact_turning_angle(
    theta0_rad: float,
    stand_theta_rad: float,
    *,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float | None = None,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return the turning angle after one stand, without the small-angle approximation."""
    theta0 = _angle(theta0_rad, "theta0_rad")
    stand = _angle(stand_theta_rad, "stand_theta_rad")
    delta = DEFAULT_DELTA_FRACTION * length_m if delta_length_m is None else delta_length_m
    short = shortened_length(length_m, delta)
    before = pendulum_speed(stand, theta0, length_m=length_m, gravity_mps2=gravity_mps2)
    after = stand_speed(before, length_m, delta)
    gravity = _finite(gravity_mps2, "gravity_mps2", positive=True)
    cosine = math.cos(stand) - (after * after) / (2.0 * gravity * short)
    if cosine < -1.0 or cosine > 1.0:
        raise ValueError("turning angle is outside the swing")
    return math.acos(cosine)


def amplitude_after_cycles(
    cycles: int,
    *,
    theta0_rad: float = DEFAULT_THETA0_RAD,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float | None = None,
    exact: bool = False,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
) -> float:
    """Return the amplitude after ``cycles`` stands at the bottom.

    Each cycle stands at the bottom and squats at the turning point, so the
    next descent starts from rest at the new amplitude with the longer length.
    """
    if type(cycles) is not int or cycles < 0:
        raise ValueError("cycles must be an integer >= 0")
    amplitude = abs(_angle(theta0_rad, "theta0_rad"))
    delta = DEFAULT_DELTA_FRACTION * length_m if delta_length_m is None else delta_length_m
    for _ in range(cycles):
        if exact:
            amplitude = exact_turning_angle(
                amplitude, 0.0, length_m=length_m, delta_length_m=delta, gravity_mps2=gravity_mps2)
        else:
            amplitude = small_angle_turning(
                amplitude, 0.0, length_m=length_m, delta_length_m=delta)
        if amplitude >= math.pi / 2:
            raise ValueError("amplitude reached the small-swing limit")
    return amplitude


def cycles_to_exceed_double(
    *,
    theta0_rad: float = DEFAULT_THETA0_RAD,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float | None = None,
    exact: bool = False,
) -> int:
    """Return the first cycle count whose amplitude is at least twice the start."""
    start = abs(_angle(theta0_rad, "theta0_rad"))
    for cycles in range(1, 65):
        if amplitude_after_cycles(
                cycles, theta0_rad=start, length_m=length_m,
                delta_length_m=delta_length_m, exact=exact) >= 2.0 * start:
            return cycles
    raise ValueError("amplitude did not double within 64 cycles")


def swing_pump_state(
    *,
    theta0_rad: float = DEFAULT_THETA0_RAD,
    stand_theta_rad: float = 0.0,
    length_m: float = DEFAULT_LENGTH_M,
    delta_length_m: float | None = None,
    cycles: int = 5,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
) -> dict[str, float]:
    """Return the closed-form swing-pump figures used by the acceptance checks."""
    delta = DEFAULT_DELTA_FRACTION * length_m if delta_length_m is None else delta_length_m
    ratio = length_ratio(length_m, delta)
    bottom = pendulum_speed(0.0, theta0_rad, length_m=length_m, gravity_mps2=gravity_mps2)
    stood = stand_speed(bottom, length_m, delta)
    small = small_angle_turning(
        theta0_rad, stand_theta_rad, length_m=length_m, delta_length_m=delta)
    exact = exact_turning_angle(
        theta0_rad, stand_theta_rad, length_m=length_m, delta_length_m=delta,
        gravity_mps2=gravity_mps2)
    after = amplitude_after_cycles(
        cycles, theta0_rad=theta0_rad, length_m=length_m, delta_length_m=delta)
    return {
        "length_ratio": ratio,
        "bottom_speed_mps": bottom,
        "stood_speed_mps": stood,
        "small_angle_turning_rad": small,
        "exact_turning_rad": exact,
        "amplitude_after_cycles_rad": after,
        "amplitude_ratio": after / abs(theta0_rad),
        "cycles_to_exceed_double": float(cycles_to_exceed_double(
            theta0_rad=theta0_rad, length_m=length_m, delta_length_m=delta)),
        "gain_per_bottom_stand": ratio ** 1.5,
    }
