"""Discrete-time RK4 simulation for a nonlinear planar double pendulum."""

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


def simulate_double_pendulum(
    duration_s: float = 4.0,
    steps: int = 4000,
    *,
    m1_kg: float = 1.0,
    m2_kg: float = 1.0,
    l1_m: float = 1.0,
    l2_m: float = 1.0,
    g_mps2: float = 9.8,
    theta1_0_rad: float = 0.6,
    theta2_0_rad: float = 0.2,
    omega1_0_rad_s: float = 0.0,
    omega2_0_rad_s: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate full nonlinear double-pendulum Lagrangian equations via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m1 = _validate_finite(m1_kg, "m1_kg", positive=True)
    m2 = _validate_finite(m2_kg, "m2_kg", positive=True)
    l1 = _validate_finite(l1_m, "l1_m", positive=True)
    l2 = _validate_finite(l2_m, "l2_m", positive=True)
    g = _validate_finite(g_mps2, "g_mps2", positive=True)
    th1 = _validate_finite(theta1_0_rad, "theta1_0_rad")
    th2 = _validate_finite(theta2_0_rad, "theta2_0_rad")
    w1 = _validate_finite(omega1_0_rad_s, "omega1_0_rad_s")
    w2 = _validate_finite(omega2_0_rad_s, "omega2_0_rad_s")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(s_th1: float, s_th2: float, s_w1: float, s_w2: float) -> tuple[float, float, float, float]:
        delta = s_th1 - s_th2
        sin_d = math.sin(delta)
        cos_d = math.cos(delta)
        denom = 2.0 * m1 + m2 - m2 * math.cos(2.0 * delta)

        alpha1 = (
            -g * (2.0 * m1 + m2) * math.sin(s_th1)
            - m2 * g * math.sin(s_th1 - 2.0 * s_th2)
            - 2.0 * sin_d * m2 * (s_w2 * s_w2 * l2 + s_w1 * s_w1 * l1 * cos_d)
        ) / (l1 * denom)
        alpha2 = (
            2.0
            * sin_d
            * (
                s_w1 * s_w1 * l1 * (m1 + m2)
                + g * (m1 + m2) * math.cos(s_th1)
                + s_w2 * s_w2 * l2 * m2 * cos_d
            )
        ) / (l2 * denom)
        return s_w1, s_w2, alpha1, alpha2

    def _energy(s_th1: float, s_th2: float, s_w1: float, s_w2: float) -> float:
        ke = (
            0.5 * (m1 + m2) * (l1 * s_w1) ** 2
            + 0.5 * m2 * (l2 * s_w2) ** 2
            + m2 * l1 * l2 * s_w1 * s_w2 * math.cos(s_th1 - s_th2)
        )
        pe = (m1 + m2) * g * l1 * (1.0 - math.cos(s_th1)) + m2 * g * l2 * (1.0 - math.cos(s_th2))
        return ke + pe

    e0 = _energy(th1, th2, w1, w2)
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "theta1_rad": th1,
                "theta2_rad": th2,
                "omega1_rad_s": w1,
                "omega2_rad_s": w2,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(th1, th2, w1, w2)
        k2 = _deriv(
            th1 + 0.5 * dt * k1[0],
            th2 + 0.5 * dt * k1[1],
            w1 + 0.5 * dt * k1[2],
            w2 + 0.5 * dt * k1[3],
        )
        k3 = _deriv(
            th1 + 0.5 * dt * k2[0],
            th2 + 0.5 * dt * k2[1],
            w1 + 0.5 * dt * k2[2],
            w2 + 0.5 * dt * k2[3],
        )
        k4 = _deriv(
            th1 + dt * k3[0],
            th2 + dt * k3[1],
            w1 + dt * k3[2],
            w2 + dt * k3[3],
        )

        th1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        th2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w1 += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        w2 += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        energy = _energy(th1, th2, w1, w2)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "theta1_rad": th1,
                    "theta2_rad": th2,
                    "omega1_rad_s": w1,
                    "omega2_rad_s": w2,
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "theta1_rad": th1,
        "theta2_rad": th2,
        "omega1_rad_s": w1,
        "omega2_rad_s": w2,
        "initial_energy_j": e0,
        "total_energy_j": _energy(th1, th2, w1, w2),
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
