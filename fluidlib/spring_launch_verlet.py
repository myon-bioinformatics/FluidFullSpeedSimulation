"""Discrete-time Velocity-Verlet check for spring-launched projectile (stdlib only).

Tracks mechanical energy conservation across the 1D spring acceleration phase
and 2D free-flight phase, and provides second-order time-step convergence checks.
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


def simulate_spring_launch(
    theta_deg: float,
    *,
    mass_kg: float = 1.0,
    spring_k: float = 200.0,
    compression_m: float = 0.25,
    natural_length_m: float = 0.0,
    gravity: float = 9.80665,
    dt: float = 1e-4,
    sample_stride: int = 50,
) -> dict[str, object]:
    """Integrate spring release and 2D projectile flight using Velocity Verlet.

    Acceleration time ends at release; flight time starts there and ends at
    ground contact. Total time is their sum; range starts at the release point.
    Reject a spring with insufficient energy for positive release speed and
    time steps outside the spring oscillator's stability interval. A stable
    step may still be too coarse to resolve release; reduce dt in that case.
    """
    angle = _finite(theta_deg, "theta_deg", positive=True)
    if angle >= 90.0:
        raise ValueError("theta_deg must be strictly between 0 and 90")
    mass = _finite(mass_kg, "mass_kg", positive=True)
    k = _finite(spring_k, "spring_k", positive=True)
    d = _finite(compression_m, "compression_m", positive=True)
    l0 = _finite(natural_length_m, "natural_length_m", nonnegative=True)
    g = _finite(gravity, "gravity", positive=True)
    step_dt = _finite(dt, "dt", positive=True)
    if type(sample_stride) is not int or sample_stride <= 0:
        raise ValueError("sample_stride must be a positive integer")

    theta = math.radians(angle)
    sin_t = math.sin(theta)
    cos_t = math.cos(theta)
    e0 = 0.5 * k * d * d
    if 2.0 * e0 / mass - 2.0 * g * d * sin_t <= 0.0:
        raise ValueError("insufficient spring energy to leave the spring")
    if step_dt * math.sqrt(k / mass) >= 2.0:
        raise ValueError("dt is outside the Velocity-Verlet stability interval")

    def accel_1d(pos_s: float) -> float:
        return (k * (d - pos_s)) / mass - g * sin_t

    s = 0.0
    v = 0.0
    a = accel_1d(s)
    if a <= 0.0:
        raise ValueError("initial spring force does not overcome gravity along guide")

    t = 0.0
    max_rel_energy_err = 0.0
    while s < d:
        s_next = s + v * step_dt + 0.5 * a * step_dt * step_dt
        if s_next >= d:
            # Solve the local Verlet position polynomial at spring release.
            delta = d - s
            dt_rem = 2.0 * delta / (v + math.sqrt(max(0.0, v * v + 2.0 * a * delta)))
            v += 0.5 * (a + accel_1d(d)) * dt_rem
            s = d
            t += dt_rem
        else:
            a_next = accel_1d(s_next)
            v_next = v + 0.5 * (a + a_next) * step_dt
            if v_next <= 0.0 or s_next <= s:
                raise ValueError("dt cannot resolve positive-speed release; reduce dt")
            s, v, a = s_next, v_next, a_next
            t += step_dt
        # Include the partial release step, not just full steps.
        e_now = 0.5 * mass * v * v + mass * g * s * sin_t + 0.5 * k * (d - s) ** 2
        max_rel_energy_err = max(max_rel_energy_err, abs(e_now - e0) / e0)

    if not math.isfinite(v) or v <= 0.0:
        raise ValueError("dt cannot resolve positive-speed release; reduce dt")
    acceleration_time = t
    v0 = v
    x = 0.0
    y = l0 * sin_t
    vx = v * cos_t
    vy = v * sin_t
    trajectory: list[tuple[float, float]] = [(x, y)]
    steps = 0
    flight_time = 0.0
    while True:
        y_next = y + vy * step_dt - 0.5 * g * step_dt * step_dt
        landed = y_next <= 0.0
        if landed:
            # Constant acceleration is exact within a Verlet step. Use the
            # positive ground-contact root, even for a first-step landing.
            root = math.sqrt(vy * vy + 2.0 * g * y)
            dt_flight = 2.0 * y / (root - vy) if vy < 0.0 else (vy + root) / g
        else:
            dt_flight = step_dt
        x += vx * dt_flight
        y = 0.0 if landed else y_next
        vy -= g * dt_flight
        flight_time += dt_flight
        steps += 1
        if landed or steps % sample_stride == 0:
            trajectory.append((x, y))
        # Check the touchdown state with its partial-step velocity as well.
        e_flight = (
            0.5 * mass * (vx * vx + vy * vy)
            + mass * g * (d * sin_t + y - l0 * sin_t)
        )
        max_rel_energy_err = max(max_rel_energy_err, abs(e_flight - e0) / e0)
        if landed:
            break

    return {
        "theta_deg": angle,
        "e0_j": e0,
        "v0_mps": v0,
        "launch_height_m": l0 * sin_t,
        "range_m": x,
        "acceleration_time_s": acceleration_time,
        "flight_time_s": flight_time,
        "total_time_s": acceleration_time + flight_time,
        "max_rel_energy_err": max_rel_energy_err,
        "trajectory": trajectory,
    }
