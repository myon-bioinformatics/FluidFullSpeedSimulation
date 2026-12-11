"""Discrete-time RK4 simulation for a nonlinear pendulum on a movable cart."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


def simulate_cart_pendulum(
    duration_s: float = 2.0,
    steps: int = 2000,
    *,
    cart_mass_kg: float = 2.0,
    bob_mass_kg: float = 1.0,
    length_m: float = 0.8,
    g_mps2: float = 9.8,
    x_cart_0_m: float = 0.0,
    v_cart_0_mps: float = 0.0,
    theta_0_rad: float = 0.4,
    omega_0_rad_s: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate coupled nonlinear cart-pendulum equations via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m_cart = _validate_finite(cart_mass_kg, "cart_mass_kg", positive=True)
    m_bob = _validate_finite(bob_mass_kg, "bob_mass_kg", positive=True)
    length = _validate_finite(length_m, "length_m", positive=True)
    g = _validate_finite(g_mps2, "g_mps2", positive=True)
    x = _validate_finite(x_cart_0_m, "x_cart_0_m")
    vx = _validate_finite(v_cart_0_mps, "v_cart_0_mps")
    theta = _validate_finite(theta_0_rad, "theta_0_rad")
    omega = _validate_finite(omega_0_rad_s, "omega_0_rad_s")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    m_total = m_cart + m_bob
    dt = t_end / n_steps

    def _deriv(s_vx: float, s_th: float, s_om: float) -> tuple[float, float, float, float]:
        sin_th = math.sin(s_th)
        cos_th = math.cos(s_th)
        denom = m_total - m_bob * cos_th * cos_th
        ax = (m_bob * length * s_om * s_om * sin_th + m_bob * g * sin_th * cos_th) / denom
        alpha = (-m_total * g * sin_th - m_bob * length * s_om * s_om * sin_th * cos_th) / (length * denom)
        return s_vx, ax, s_om, alpha

    def _metrics(s_vx: float, s_th: float, s_om: float) -> tuple[float, float]:
        cos_th = math.cos(s_th)
        sin_th = math.sin(s_th)
        vx_bob = s_vx + length * s_om * cos_th
        vy_bob = length * s_om * sin_th
        ke = 0.5 * m_cart * s_vx * s_vx + 0.5 * m_bob * (vx_bob * vx_bob + vy_bob * vy_bob)
        pe = m_bob * g * length * (1.0 - cos_th)
        px = m_cart * s_vx + m_bob * vx_bob
        return ke + pe, px

    e0, p0 = _metrics(vx, theta, omega)
    max_energy_error = 0.0
    max_momentum_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_cart_m": x,
                "v_cart_mps": vx,
                "theta_rad": theta,
                "omega_rad_s": omega,
                "total_energy_j": e0,
                "momentum_x_kg_mps": p0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(vx, theta, omega)
        k2 = _deriv(vx + 0.5 * dt * k1[1], theta + 0.5 * dt * k1[2], omega + 0.5 * dt * k1[3])
        k3 = _deriv(vx + 0.5 * dt * k2[1], theta + 0.5 * dt * k2[2], omega + 0.5 * dt * k2[3])
        k4 = _deriv(vx + dt * k3[1], theta + dt * k3[2], omega + dt * k3[3])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        vx += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        theta += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        omega += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        energy, px = _metrics(vx, theta, omega)
        max_energy_error = max(max_energy_error, abs(energy - e0))
        max_momentum_error = max(max_momentum_error, abs(px - p0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_cart_m": x,
                    "v_cart_mps": vx,
                    "theta_rad": theta,
                    "omega_rad_s": omega,
                    "total_energy_j": energy,
                    "momentum_x_kg_mps": px,
                }
            )

    e_final, p_final = _metrics(vx, theta, omega)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_cart_m": x,
        "v_cart_mps": vx,
        "theta_rad": theta,
        "omega_rad_s": omega,
        "initial_energy_j": e0,
        "total_energy_j": e_final,
        "max_energy_error_j": max_energy_error,
        "initial_momentum_x_kg_mps": p0,
        "momentum_x_kg_mps": p_final,
        "max_momentum_error_kg_mps": max_momentum_error,
        "samples": samples,
    }
