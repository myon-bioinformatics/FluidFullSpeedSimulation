"""Discrete-time RK4 simulation for a damped MagSafe magnetic snap ring."""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _wrap_angle_rad(angle_rad: float) -> float:
    wrapped = math.remainder(angle_rad, math.tau)
    return math.pi if wrapped == -math.pi else (0.0 if wrapped == 0.0 else wrapped)


def _potential_and_forces(
    x_mm: float,
    y_mm: float,
    theta_rad: float,
    *,
    k_r: float,
    k_t: float,
    sigma_r: float,
    sigma_t: float,
) -> tuple[float, float, float, float]:
    r2 = x_mm * x_mm + y_mm * y_mm
    w_r = math.exp(-0.5 * r2 / (sigma_r * sigma_r))
    w_t = math.exp(-0.5 * r2 / (sigma_t * sigma_t))
    cos_t = math.cos(theta_rad)
    sin_t = math.sin(theta_rad)
    potential = -k_r * w_r - k_t * w_t * cos_t
    stiffness = (k_r / (sigma_r * sigma_r)) * w_r + (k_t / (sigma_t * sigma_t)) * w_t * cos_t
    fx = -stiffness * x_mm
    fy = -stiffness * y_mm
    torque = -k_t * w_t * sin_t
    return potential, fx, fy, torque


def _classify(
    r_mm: float,
    theta_rad: float,
    capture_r: float,
    snap_r_eps: float,
    snap_a_eps_deg: float,
) -> str:
    if r_mm > capture_r:
        return "outside"
    if r_mm <= snap_r_eps and abs(math.degrees(_wrap_angle_rad(theta_rad))) <= snap_a_eps_deg:
        return "snapped"
    return "capturing"


def simulate_magsafe_snap(
    duration_s: float = 2.0,
    steps: int = 1000,
    *,
    x0_mm: float = 10.0,
    y0_mm: float = 4.0,
    vx0_mm_s: float = 0.0,
    vy0_mm_s: float = 0.0,
    theta0_deg: float = 35.0,
    omega0_deg_s: float = 0.0,
    mass_kg: float = 0.05,
    inertia_kg_m2: float = 2.0e-3,
    radial_strength: float = 1.0,
    angular_strength: float = 0.35,
    radial_scale_mm: float = 8.1,
    angular_scale_mm: float = 8.1,
    radial_damping: float = 0.05,
    angular_damping: float = 0.02,
    capture_radius_mm: float = 18.0,
    snap_radius_eps_mm: float = 0.5,
    snap_angle_eps_deg: float = 1.5,
    sample_count: int = 60,
) -> dict[str, Any]:
    """Integrate the damped MagSafe 2D translation + rotation potential system via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    x = validate_finite(x0_mm, "x0_mm")
    y = validate_finite(y0_mm, "y0_mm")
    vx = validate_finite(vx0_mm_s, "vx0_mm_s")
    vy = validate_finite(vy0_mm_s, "vy0_mm_s")
    theta = math.radians(validate_finite(theta0_deg, "theta0_deg"))
    omega = math.radians(validate_finite(omega0_deg_s, "omega0_deg_s"))
    mass = validate_finite(mass_kg, "mass_kg", positive=True)
    inertia = validate_finite(inertia_kg_m2, "inertia_kg_m2", positive=True)
    k_r = validate_finite(radial_strength, "radial_strength", nonnegative=True)
    k_t = validate_finite(angular_strength, "angular_strength", nonnegative=True)
    sigma_r = validate_finite(radial_scale_mm, "radial_scale_mm", positive=True)
    sigma_t = validate_finite(angular_scale_mm, "angular_scale_mm", positive=True)
    c_r = validate_finite(radial_damping, "radial_damping", nonnegative=True)
    c_t = validate_finite(angular_damping, "angular_damping", nonnegative=True)
    cap_r = validate_finite(capture_radius_mm, "capture_radius_mm", positive=True)
    snap_r = validate_finite(snap_radius_eps_mm, "snap_radius_eps_mm", nonnegative=True)
    snap_a = validate_finite(snap_angle_eps_deg, "snap_angle_eps_deg", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    w_damp = 0.0

    def _energy(sx: float, sy: float, svx: float, svy: float, sth: float, som: float) -> tuple[float, float, float, float, float]:
        pot, fx, fy, tau = _potential_and_forces(
            sx, sy, sth, k_r=k_r, k_t=k_t, sigma_r=sigma_r, sigma_t=sigma_t
        )
        ke = 0.5 * mass * (svx * svx + svy * svy) + 0.5 * inertia * som * som
        return ke + pot, pot, fx, fy, tau

    def _deriv(_t: float, state: tuple[float, ...]) -> tuple[float, ...]:
        sx, sy, svx, svy, sth, som, _ = state
        _, fx, fy, tau = _potential_and_forces(
            sx, sy, sth, k_r=k_r, k_t=k_t, sigma_r=sigma_r, sigma_t=sigma_t
        )
        ax = (fx - c_r * svx) / mass
        ay = (fy - c_r * svy) / mass
        alpha = (tau - c_t * som) / inertia
        power_loss = c_r * (svx * svx + svy * svy) + c_t * som * som
        return (svx, svy, ax, ay, som, alpha, power_loss)

    e0, pot0, fx0, fy0, tau0 = _energy(x, y, vx, vy, theta, omega)
    max_energy_error = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    observations: list[dict[str, float | str]] = []

    def _row(time_s: float, sx: float, sy: float, sth: float, pot: float, fx: float, fy: float, tau: float, total_e: float, diss: float) -> dict[str, float | str]:
        r_mm = math.hypot(sx, sy)
        th_deg = math.degrees(_wrap_angle_rad(sth))
        st = _classify(r_mm, sth, cap_r, snap_r, snap_a)
        return {
            "time_s": time_s,
            "x_mm": sx,
            "y_mm": sy,
            "r_mm": r_mm,
            "theta_deg": th_deg,
            "fx": fx,
            "fy": fy,
            "torque": tau,
            "potential": pot,
            "total_energy": total_e,
            "dissipated_energy": diss,
            "state": st,
        }

    init_state = _classify(math.hypot(x, y), theta, cap_r, snap_r, snap_a)
    snap_time_s: float | None = 0.0 if init_state == "snapped" else None
    if 0 in sample_idx:
        observations.append(_row(0.0, x, y, theta, pot0, fx0, fy0, tau0, e0, 0.0))

    for step in range(1, n_steps + 1):
        x, y, vx, vy, theta, omega, w_damp = rk4_step(
            _deriv, (step - 1) * dt, (x, y, vx, vy, theta, omega, w_damp), dt
        )
        t_cur = step * dt
        total_e, pot_c, fx_c, fy_c, tau_c = _energy(x, y, vx, vy, theta, omega)
        max_energy_error = max(max_energy_error, abs((total_e + w_damp) - e0))

        cur_state = _classify(math.hypot(x, y), theta, cap_r, snap_r, snap_a)
        if cur_state == "snapped" and snap_time_s is None:
            snap_time_s = t_cur

        if step in sample_idx:
            observations.append(_row(t_cur, x, y, theta, pot_c, fx_c, fy_c, tau_c, total_e, w_damp))

    final_e, _, _, _, _ = _energy(x, y, vx, vy, theta, omega)
    final_r = math.hypot(x, y)
    final_theta_deg = math.degrees(_wrap_angle_rad(theta))
    final_state = _classify(final_r, theta, cap_r, snap_r, snap_a)

    return {
        "model": "magsafe_snap",
        "duration_s": t_end,
        "steps": n_steps,
        "dt_s": dt,
        "final_r_mm": final_r,
        "final_theta_deg": final_theta_deg,
        "final_state": final_state,
        "snapped": final_state == "snapped",
        "snap_time_s": snap_time_s,
        "initial_energy": e0,
        "final_energy": final_e,
        "dissipated_energy": w_damp,
        "max_energy_error": max_energy_error,
        "observations": numbered_observations(observations),
    }
