"""Discrete-time RK4 simulation for two-level quantum Rabi Bloch-vector dynamics."""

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


def simulate_rabi_bloch_vector(
    duration_s: float = 6.0,
    steps: int = 2000,
    *,
    rabi_omega_rad_s: float = 2.0,
    detuning_rad_s: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate optical Bloch equations (u, v, w) for a driven two-level system via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    omega0 = _validate_finite(rabi_omega_rad_s, "rabi_omega_rad_s", positive=True)
    delta = _validate_finite(detuning_rad_s, "detuning_rad_s")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    u = 0.0
    v = 0.0
    w = -1.0
    dt = t_end / n_steps
    max_norm_error = 0.0

    def _deriv(su: float, sv: float, sw: float) -> tuple[float, float, float]:
        return -delta * sv, delta * su - omega0 * sw, omega0 * sv

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "u": u, "v": v, "w": w, "p_excited": 0.5 * (1.0 + w)})

    for step in range(1, n_steps + 1):
        k1 = _deriv(u, v, w)
        k2 = _deriv(u + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1], w + 0.5 * dt * k1[2])
        k3 = _deriv(u + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1], w + 0.5 * dt * k2[2])
        k4 = _deriv(u + dt * k3[0], v + dt * k3[1], w + dt * k3[2])

        u += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        norm = math.sqrt(u * u + v * v + w * w)
        max_norm_error = max(max_norm_error, abs(norm - 1.0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "u": u,
                    "v": v,
                    "w": w,
                    "p_excited": 0.5 * (1.0 + w),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "u": u,
        "v": v,
        "w": w,
        "p_excited": 0.5 * (1.0 + w),
        "max_norm_error": max_norm_error,
        "samples": samples,
    }
