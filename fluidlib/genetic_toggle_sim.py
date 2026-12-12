"""Discrete-time RK4 simulation for a bistable genetic toggle switch."""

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


def simulate_genetic_toggle(
    duration_s: float = 15.0,
    steps: int = 1500,
    *,
    alpha: float = 4.0,
    hill_n: float = 2.0,
    u0: float = 2.5,
    v0: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate mutual-repression genetic toggle switch via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    a = _validate_finite(alpha, "alpha", positive=True)
    n = _validate_finite(hill_n, "hill_n", positive=True)
    u = _validate_finite(u0, "u0", nonnegative=True)
    v = _validate_finite(v0, "v0", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(su: float, sv: float) -> tuple[float, float]:
        du = a / (1.0 + (max(sv, 0.0) ** n)) - su
        dv = a / (1.0 + (max(su, 0.0) ** n)) - sv
        return du, dv

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "u": u, "v": v})

    for step in range(1, n_steps + 1):
        k1 = _deriv(u, v)
        k2 = _deriv(u + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1])
        k3 = _deriv(u + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1])
        k4 = _deriv(u + dt * k3[0], v + dt * k3[1])

        u += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            samples.append({"time_s": step * dt, "u": u, "v": v})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "u": u,
        "v": v,
        "samples": samples,
    }
