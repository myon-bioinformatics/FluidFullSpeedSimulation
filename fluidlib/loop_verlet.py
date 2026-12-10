"""Discrete-time Velocity-Verlet integrator for vertical circular loop motion (stdlib only).

Integrates theta'' = -(g/R) * sin(theta) from the bottom (theta=0) toward the
top (theta=pi), tracking mechanical energy conservation and dimensionless normal
force N/(m*g) = R*omega^2/g + cos(theta).
"""

from __future__ import annotations

import math


def _finite(value: object, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        out = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(out):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and out <= 0.0) or (nonnegative and out < 0.0):
        raise ValueError(f"{name} is out of range")
    return out


def simulate_loop(
    v_launch_mps: float,
    radius_m: float,
    *,
    gravity: float = 9.80665,
    dt: float = 1e-4,
    max_time_s: float = 10.0,
    sample_stride: int = 50,
) -> dict[str, object]:
    """Integrate the ascent with resolved first events and a bounded step budget.

    Reject steps larger than 0.05 radians at the initial angular speed or
    0.05 in oscillator-scaled time, and budgets above one million steps.
    Event locations are numerical estimates; refine dt near critical speeds.
    """
    v0 = _finite(v_launch_mps, "v_launch_mps", positive=True)
    r = _finite(radius_m, "radius_m", positive=True)
    g = _finite(gravity, "gravity", positive=True)
    step_dt = _finite(dt, "dt", positive=True)
    t_limit = _finite(max_time_s, "max_time_s", positive=True)
    if type(sample_stride) is not int or sample_stride <= 0:
        raise ValueError("sample_stride must be a positive integer")

    theta = 0.0
    omega = v0 / r
    gravity_scale = g / r
    gr = g * r
    speed_sq = v0 * v0
    if not all(math.isfinite(x) and x > 0.0 for x in
               (omega, gravity_scale, gr, speed_sq, speed_sq / gr if gr else 0.0, 2.0 * r)):
        raise ValueError("physical scales must be positive and finite")
    e0 = 0.5 * speed_sq
    if e0 == 0.0:
        raise ValueError("initial energy is too small to represent")
    if step_dt * max(omega, math.sqrt(gravity_scale)) > 0.05:
        raise ValueError("dt is too coarse to resolve loop events; reduce dt")
    budget = t_limit / step_dt
    if not math.isfinite(budget) or budget > 1_000_000:
        raise ValueError("step budget exceeds one million")
    alpha = 0.0
    t = 0.0
    max_rel_energy_err = 0.0
    trajectory: list[tuple[float, float]] = [(0.0, 0.0)]

    clears_loop = False
    detach_angle_deg: float | None = None
    turnaround_angle_deg: float | None = None

    def advance(h):
        angle = theta + omega * h + 0.5 * alpha * h * h
        acceleration = -gravity_scale * math.sin(angle)
        velocity = omega + 0.5 * (alpha + acceleration) * h
        return angle, velocity, acceleration

    def normal(angle, velocity, _acceleration):
        return (r * velocity) ** 2 / gr + math.cos(angle)

    def crossing(h, reached):
        low = 0.0
        for _ in range(40):
            middle = (low + h) * 0.5
            if reached(*advance(middle)):
                h = middle
            else:
                low = middle
        return h

    for steps in range(1, max(1, math.ceil(budget)) + 1):
        end = min(steps * step_dt, t_limit)
        h = end - t
        if h <= 0.0:
            break
        candidate = advance(h)
        event = None
        # Limit to the ascending arc before testing contact: evaluating after
        # the top or after reversal can hide a preceding loss of contact.
        if candidate[1] <= 0.0:
            h = crossing(h, lambda angle, velocity, acceleration: velocity <= 0.0)
            candidate = advance(h)
            event = "turnaround"
        if candidate[0] >= math.pi:
            h = crossing(h, lambda angle, velocity, acceleration: angle >= math.pi)
            candidate = advance(h)
            event = "top"
        if normal(*candidate) < 0.0:
            h = crossing(h, lambda *state: normal(*state) < 0.0)
            candidate = advance(h)
            event = "detach"

        theta, omega, alpha = candidate
        t = t + h if event else end
        speed_sq = (r * omega) ** 2
        e_now = 0.5 * speed_sq + gr * (1.0 - math.cos(theta))
        max_rel_energy_err = max(max_rel_energy_err, abs(e_now - e0) / e0)

        clears_loop = event == "top"
        if event == "detach":
            detach_angle_deg = math.degrees(theta)
        elif event == "turnaround":
            turnaround_angle_deg = math.degrees(theta)
        if event or steps % sample_stride == 0 or t >= t_limit:
            trajectory.append((0.0, 2.0 * r) if clears_loop else
                              (r * math.sin(theta), r * (1.0 - math.cos(theta))))
        if event:
            break

    return {
        "clears_loop": clears_loop,
        "detach_angle_deg": detach_angle_deg,
        "turnaround_angle_deg": turnaround_angle_deg,
        "flight_time_s": t,
        "max_rel_energy_err": max_rel_energy_err,
        "trajectory": trajectory,
    }
