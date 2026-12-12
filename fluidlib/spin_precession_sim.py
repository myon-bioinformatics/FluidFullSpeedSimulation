"""Discrete-time RK4 simulation for Landau-Lifshitz-Gilbert damped spin precession."""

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


def simulate_spin_precession(
    duration_s: float = 10.0,
    steps: int = 2000,
    *,
    gyro_ratio: float = 1.0,
    bz_tesla: float = 2.0,
    damping_alpha: float = 0.1,
    theta0_rad: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate LLG spin precession dm/dt = -g*(m x B) - a*g*(m x (m x B)) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    gamma = _validate_finite(gyro_ratio, "gyro_ratio", positive=True)
    bz = _validate_finite(bz_tesla, "bz_tesla", positive=True)
    alpha = _validate_finite(damping_alpha, "damping_alpha", nonnegative=True)
    theta0 = _validate_finite(theta0_rad, "theta0_rad", positive=True)
    if theta0 >= math.pi:
        raise ValueError("theta0_rad must be in (0, pi)")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    omega_l = gamma * bz
    mx = math.sin(theta0)
    my = 0.0
    mz = math.cos(theta0)
    dt = t_end / n_steps
    max_norm_error = 0.0

    def _deriv(sx: float, sy: float, sz: float) -> tuple[float, float, float]:
        dmx = omega_l * (-sy + alpha * sx * sz)
        dmy = omega_l * (sx + alpha * sy * sz)
        dmz = omega_l * (-alpha * (sx * sx + sy * sy))
        return dmx, dmy, dmz

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "mx": mx,
                "my": my,
                "mz": mz,
                "norm": math.sqrt(mx * mx + my * my + mz * mz),
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(mx, my, mz)
        k2 = _deriv(mx + 0.5 * dt * k1[0], my + 0.5 * dt * k1[1], mz + 0.5 * dt * k1[2])
        k3 = _deriv(mx + 0.5 * dt * k2[0], my + 0.5 * dt * k2[1], mz + 0.5 * dt * k2[2])
        k4 = _deriv(mx + dt * k3[0], my + dt * k3[1], mz + dt * k3[2])

        mx += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        my += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        mz += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        norm = math.sqrt(mx * mx + my * my + mz * mz)
        max_norm_error = max(max_norm_error, abs(norm - 1.0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "mx": mx,
                    "my": my,
                    "mz": mz,
                    "norm": norm,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "mx": mx,
        "my": my,
        "mz": mz,
        "max_norm_error": max_norm_error,
        "samples": samples,
    }
