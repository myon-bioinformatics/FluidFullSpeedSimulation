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
    """Integrate spring release and 2D projectile flight using Velocity Verlet."""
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
            frac = (d - s) / max(s_next - s, 1e-18)
            dt_rem = step_dt * frac
            a_end = accel_1d(d)
            v = v + 0.5 * (a + a_end) * dt_rem
            s = d
            t += dt_rem
            break
        a_next = accel_1d(s_next)
        v_next = v + 0.5 * (a + a_next) * step_dt
        if v_next < 0.0:
            raise ValueError("mass stalled before leaving the spring")
        s, v, a = s_next, v_next, a_next
        t += step_dt
        e_now = 0.5 * mass * v * v + mass * g * s * sin_t + 0.5 * k * (d - s) ** 2
        max_rel_energy_err = max(max_rel_energy_err, abs(e_now - e0) / e0)

    x = 0.0
    y = l0 * sin_t
    vx = v * cos_t
    vy = v * sin_t
    trajectory: list[tuple[float, float]] = [(x, y)]
    steps = 0
    while y >= 0.0 or steps == 0:
        x_next = x + vx * step_dt
        y_next = y + vy * step_dt - 0.5 * g * step_dt * step_dt
        vy_next = vy - g * step_dt
        if y_next < 0.0 and steps > 0:
            frac = y / max(y - y_next, 1e-18)
            x = x + (x_next - x) * frac
            y = 0.0
            t += step_dt * frac
            trajectory.append((x, y))
            break
        x, y, vy = x_next, y_next, vy_next
        t += step_dt
        steps += 1
        if steps % sample_stride == 0:
            trajectory.append((x, y))
        e_flight = (
            0.5 * mass * (vx * vx + vy * vy)
            + mass * g * (d * sin_t + (y - l0 * sin_t))
        )
        max_rel_energy_err = max(max_rel_energy_err, abs(e_flight - e0) / e0)

    return {
        "theta_deg": angle,
        "range_m": x,
        "flight_time_s": t,
        "max_rel_energy_err": max_rel_energy_err,
        "trajectory": trajectory,
    }


def verify_convergence(
    theta_deg: float,
    analytic_range_m: float,
    *,
    dt_coarse: float = 2e-3,
    **params: float,
) -> dict[str, float]:
    """Compare coarse vs half-step errors against an independent analytic range."""
    ref = _finite(analytic_range_m, "analytic_range_m", positive=True)
    dt_c = _finite(dt_coarse, "dt_coarse", positive=True)
    dt_f = dt_c * 0.5
    res_c = simulate_spring_launch(theta_deg, dt=dt_c, **params)
    res_f = simulate_spring_launch(theta_deg, dt=dt_f, **params)
    err_c = abs(float(res_c["range_m"]) - ref)
    err_f = abs(float(res_f["range_m"]) - ref)
    return {
        "err_coarse": err_c,
        "err_fine": err_f,
        "ratio": err_c / max(err_f, 1e-18),
    }
