"""Closed-form finite belt-fed spring-shooter magazine (stdlib only).

Motor-driven Technic tread carrying equally spaced spring shooters. Belt
speed is v = ω r; the shot interval is pitch / v. Magazine capacity is
finite: this is rapid fire until the hopper empties, not an infinite
loop. One shooter's projectile after the inverted-slope trigger is
delegated to ``spring_launch_reference.analytic_launch``.

``feed_jam`` is a discrete geometric gate (feed steeper than the allowed
angle), not a measured jam probability. Defaults are model parameters,
not measurements from a particular video. Discrete still sims belong in
FluidFullSpeedSimulation; math proposition judging belongs in Aoi.
"""

from __future__ import annotations

import math

from ssislib.spring_launch_reference import analytic_launch
from ssislib.vacuum_validation import _finite

__all__ = (
    "DEFAULT_MAGAZINE",
    "DEFAULT_PITCH_M",
    "DEFAULT_SPROCKET_RADIUS_M",
    "DEFAULT_SPROCKET_TEETH",
    "belt_cycle_state",
    "belt_speed_mps",
    "empty_time_s",
    "feed_jam",
    "one_shot_launch",
    "rate_of_fire_hz",
    "remaining_loaded",
    "shot_period_s",
    "shot_time_s",
)

# Model defaults for a 1×4 shooter on a Technic tread. Not Short measurements.
DEFAULT_PITCH_M = 0.032
DEFAULT_SPROCKET_TEETH = 16
DEFAULT_SPROCKET_RADIUS_M = 0.016
DEFAULT_MAGAZINE = 30


def _require_int(value: object, name: str, *, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise ValueError(f"{name} must be an int >= {minimum}")
    return value


def belt_speed_mps(
    omega_rad_s: float,
    *,
    sprocket_radius_m: float = DEFAULT_SPROCKET_RADIUS_M,
) -> float:
    """Return belt speed v = ω r [m/s]."""
    omega = _finite(omega_rad_s, "omega_rad_s")
    radius = _finite(sprocket_radius_m, "sprocket_radius_m", positive=True)
    return omega * radius


def shot_period_s(
    belt_speed_mps: float,
    *,
    pitch_m: float = DEFAULT_PITCH_M,
) -> float:
    """Return the interval between shots: pitch / v [s]. Raise if v <= 0."""
    speed = _finite(belt_speed_mps, "belt_speed_mps")
    if speed <= 0.0:
        raise ValueError("belt_speed_mps must be positive")
    pitch = _finite(pitch_m, "pitch_m", positive=True)
    return pitch / speed


def rate_of_fire_hz(
    belt_speed_mps: float,
    *,
    pitch_m: float = DEFAULT_PITCH_M,
) -> float:
    """Return cyclic rate v / pitch [Hz]. Raise if v <= 0."""
    speed = _finite(belt_speed_mps, "belt_speed_mps")
    if speed <= 0.0:
        raise ValueError("belt_speed_mps must be positive")
    pitch = _finite(pitch_m, "pitch_m", positive=True)
    return speed / pitch


def shot_time_s(n: int, *, t0_s: float, period_s: float) -> float:
    """Return the time of shot n: t0 + n · period, for n = 0, 1, 2, …"""
    index = _require_int(n, "n", minimum=0)
    t0 = _finite(t0_s, "t0_s")
    period = _finite(period_s, "period_s", positive=True)
    return t0 + index * period


def remaining_loaded(n_fired: int, magazine: int) -> int:
    """Return max(0, magazine − n_fired) rounds still loaded."""
    fired = _require_int(n_fired, "n_fired", minimum=0)
    mag = _require_int(magazine, "magazine", minimum=0)
    return max(0, mag - fired)


def feed_jam(*, feed_angle_deg: float, max_feed_angle_deg: float) -> bool:
    """Return True when the feed angle is steeper than the allowed angle.

    This is a discrete geometric gate, not a measured jam probability.
    Equal to the threshold is not a jam.
    """
    feed = _finite(feed_angle_deg, "feed_angle_deg", nonnegative=True)
    allowed = _finite(max_feed_angle_deg, "max_feed_angle_deg", nonnegative=True)
    return feed > allowed


def empty_time_s(magazine: int, period_s: float, t0_s: float = 0.0) -> float:
    """Return the time of the last shot, or ``t0_s`` when the magazine is empty."""
    mag = _require_int(magazine, "magazine", minimum=0)
    period = _finite(period_s, "period_s", positive=True)
    t0 = _finite(t0_s, "t0_s")
    if mag == 0:
        return t0
    return shot_time_s(mag - 1, t0_s=t0, period_s=period)


def one_shot_launch(theta_deg: float, **spring_kwargs: float) -> dict[str, float]:
    """Return one spring-launched projectile after trigger.

    Thin wrapper around ``analytic_launch``; spring internals stay there.
    """
    return analytic_launch(theta_deg, **spring_kwargs)


def belt_cycle_state(
    time_s: float,
    *,
    omega_rad_s: float,
    magazine: int,
    pitch_m: float,
    sprocket_radius_m: float,
    t0_s: float = 0.0,
) -> dict[str, float | int | None]:
    """Return belt travel, shots fired, remaining load, and next shot time.

    Shots fire at t0, t0+T, … while the magazine lasts. ``shots_fired`` is
    clamped to ``magazine``. ``next_shot_time_s`` is None once empty.
    """
    t = _finite(time_s, "time_s")
    t0 = _finite(t0_s, "t0_s")
    mag = _require_int(magazine, "magazine", minimum=0)
    omega = _finite(omega_rad_s, "omega_rad_s", positive=True)
    speed = belt_speed_mps(omega, sprocket_radius_m=sprocket_radius_m)
    period = shot_period_s(speed, pitch_m=pitch_m)
    rate = rate_of_fire_hz(speed, pitch_m=pitch_m)
    travel = speed * t

    if mag == 0 or t < t0:
        shots = 0
    else:
        raw = int(math.floor((t - t0) / period)) + 1
        shots = min(mag, raw)
    remaining = remaining_loaded(shots, mag)
    if remaining == 0:
        next_shot: float | None = None
    elif t < t0:
        next_shot = t0
    else:
        next_shot = shot_time_s(shots, t0_s=t0, period_s=period)

    return {
        "time_s": t,
        "belt_travel_m": travel,
        "belt_speed_mps": speed,
        "shots_fired": shots,
        "remaining": remaining,
        "next_shot_time_s": next_shot,
        "rate_hz": rate,
        "period_s": period,
        "magazine": mag,
        "t0_s": t0,
    }
