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
    """Integrate circular-track motion from theta=0 with initial speed v_launch_mps."""
    v0 = _finite(v_launch_mps, "v_launch_mps", positive=True)
    r = _finite(radius_m, "radius_m", positive=True)
    g = _finite(gravity, "gravity", positive=True)
    step_dt = _finite(dt, "dt", positive=True)
    t_limit = _finite(max_time_s, "max_time_s", positive=True)
    if type(sample_stride) is not int or sample_stride <= 0:
        raise ValueError("sample_stride must be a positive integer")

    theta = 0.0
    omega = v0 / r
    e0 = 0.5 * v0 * v0
    alpha = -(g / r) * math.sin(theta)
    t = 0.0
    steps = 0
    max_rel_energy_err = 0.0
    trajectory: list[tuple[float, float]] = [(0.0, 0.0)]

    clears_loop = False
    detach_angle_deg: float | None = None
    turnaround_angle_deg: float | None = None

    while t < t_limit:
        theta_next = theta + omega * step_dt + 0.5 * alpha * step_dt * step_dt
        alpha_next = -(g / r) * math.sin(theta_next)
        omega_next = omega + 0.5 * (alpha + alpha_next) * step_dt
        theta, omega, alpha = theta_next, omega_next, alpha_next
        t += step_dt
        steps += 1

        speed_sq = (r * omega) ** 2
        e_now = 0.5 * speed_sq + g * r * (1.0 - math.cos(theta))
        max_rel_energy_err = max(max_rel_energy_err, abs(e_now - e0) / e0)
        normal_over_mg = speed_sq / (g * r) + math.cos(theta)

        if steps % sample_stride == 0:
            trajectory.append((r * math.sin(theta), r * (1.0 - math.cos(theta))))

        if theta >= math.pi:
            clears_loop = True
            trajectory.append((0.0, 2.0 * r))
            break
        if normal_over_mg < 0.0:
            detach_angle_deg = math.degrees(theta)
            trajectory.append((r * math.sin(theta), r * (1.0 - math.cos(theta))))
            break
        if omega <= 0.0:
            turnaround_angle_deg = math.degrees(theta)
            trajectory.append((r * math.sin(theta), r * (1.0 - math.cos(theta))))
            break

    return {
        "clears_loop": clears_loop,
        "detach_angle_deg": detach_angle_deg,
        "turnaround_angle_deg": turnaround_angle_deg,
        "flight_time_s": t,
        "max_rel_energy_err": max_rel_energy_err,
        "trajectory": trajectory,
    }
