"""Discrete-time RK4 simulation for horizontal Coriolis inertial oscillations."""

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


def simulate_coriolis_inertial(
    duration_s: float = 86400.0,
    steps: int = 2000,
    *,
    omega_earth_rad_s: float = 7.292115e-5,
    latitude_deg: float = 35.0,
    vx0_mps: float = 10.0,
    vy0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate horizontal Coriolis inertial motion via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    omega = _validate_finite(omega_earth_rad_s, "omega_earth_rad_s", positive=True)
    lat = _validate_finite(latitude_deg, "latitude_deg")
    if lat <= -90.0 or lat >= 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be in (-90, 90) and non-zero")
    vx = _validate_finite(vx0_mps, "vx0_mps")
    vy = _validate_finite(vy0_mps, "vy0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    f = 2.0 * omega * math.sin(math.radians(lat))
    dt = t_end / n_steps
    x = 0.0
    y = 0.0
    s0 = math.hypot(vx, vy)
    max_speed_error = 0.0

    def _deriv(svx: float, svy: float) -> tuple[float, float, float, float]:
        return svx, svy, f * svy, -f * svx

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x_m": x, "y_m": y, "vx_mps": vx, "vy_mps": vy, "speed_mps": s0})

    for step in range(1, n_steps + 1):
        k1 = _deriv(vx, vy)
        k2 = _deriv(vx + 0.5 * dt * k1[2], vy + 0.5 * dt * k1[3])
        k3 = _deriv(vx + 0.5 * dt * k2[2], vy + 0.5 * dt * k2[3])
        k4 = _deriv(vx + dt * k3[2], vy + dt * k3[3])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        vx += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        vy += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        spd = math.hypot(vx, vy)
        max_speed_error = max(max_speed_error, abs(spd - s0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "vx_mps": vx,
                    "vy_mps": vy,
                    "speed_mps": spd,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "initial_speed_mps": s0,
        "speed_mps": math.hypot(vx, vy),
        "max_speed_error_mps": max_speed_error,
        "samples": samples,
    }
