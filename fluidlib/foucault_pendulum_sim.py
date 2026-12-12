"""Discrete-time RK4 simulation for a Foucault pendulum on a rotating Earth."""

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


def simulate_foucault_pendulum(
    duration_s: float = 300.0,
    steps: int = 6000,
    *,
    length_m: float = 10.0,
    g_mps2: float = 9.8,
    latitude_deg: float = 35.0,
    omega_earth_rad_s: float = 7.292115e-5,
    x0_m: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 2D Foucault pendulum motion with Coriolis coupling via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    length = _validate_finite(length_m, "length_m", positive=True)
    g = _validate_finite(g_mps2, "g_mps2", positive=True)
    lat = _validate_finite(latitude_deg, "latitude_deg")
    if lat <= -90.0 or lat >= 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be in (-90, 90) and non-zero")
    omega_e = _validate_finite(omega_earth_rad_s, "omega_earth_rad_s", positive=True)
    x = _validate_finite(x0_m, "x0_m")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    omega0_sq = g / length
    two_oz = 2.0 * omega_e * math.sin(math.radians(lat))
    y = 0.0
    vx = 0.0
    vy = 0.0
    dt = t_end / n_steps

    def _deriv(sx: float, sy: float, svx: float, svy: float) -> tuple[float, float, float, float]:
        ax = two_oz * svy - omega0_sq * sx
        ay = -two_oz * svx - omega0_sq * sy
        return svx, svy, ax, ay

    def _energy(sx: float, sy: float, svx: float, svy: float) -> float:
        return 0.5 * (svx * svx + svy * svy) + 0.5 * omega0_sq * (sx * sx + sy * sy)

    e0 = _energy(x, y, vx, vy)
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x_m": x, "y_m": y, "specific_energy_j_per_kg": e0})

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, y, vx, vy)
        k2 = _deriv(
            x + 0.5 * dt * k1[0],
            y + 0.5 * dt * k1[1],
            vx + 0.5 * dt * k1[2],
            vy + 0.5 * dt * k1[3],
        )
        k3 = _deriv(
            x + 0.5 * dt * k2[0],
            y + 0.5 * dt * k2[1],
            vx + 0.5 * dt * k2[2],
            vy + 0.5 * dt * k2[3],
        )
        k4 = _deriv(x + dt * k3[0], y + dt * k3[1], vx + dt * k3[2], vy + dt * k3[3])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        vx += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        vy += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        energy = _energy(x, y, vx, vy)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "y_m": y,
                    "specific_energy_j_per_kg": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "y_m": y,
        "vx_mps": vx,
        "vy_mps": vy,
        "initial_energy_j_per_kg": e0,
        "max_energy_error_j_per_kg": max_energy_error,
        "samples": samples,
    }
