"""Discrete-time RK4 simulation for Lotka-Volterra predator-prey dynamics."""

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


def simulate_predator_prey(
    duration_s: float = 10.0,
    steps: int = 4000,
    *,
    alpha: float = 1.0,
    beta: float = 0.1,
    gamma: float = 1.5,
    delta: float = 0.075,
    prey0: float = 20.0,
    predator0: float = 5.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Lotka-Volterra predator-prey equations and invariant V via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    a = _validate_finite(alpha, "alpha", positive=True)
    b = _validate_finite(beta, "beta", positive=True)
    g = _validate_finite(gamma, "gamma", positive=True)
    d = _validate_finite(delta, "delta", positive=True)
    x = _validate_finite(prey0, "prey0", positive=True)
    y = _validate_finite(predator0, "predator0", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(sx: float, sy: float) -> tuple[float, float]:
        return a * sx - b * sx * sy, d * sx * sy - g * sy

    def _invariant(sx: float, sy: float) -> float:
        if sx <= 0.0 or sy <= 0.0:
            raise ValueError("population became non-positive during integration")
        return d * sx - g * math.log(sx) + b * sy - a * math.log(sy)

    v0 = _invariant(x, y)
    max_invariant_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "prey": x, "predator": y, "invariant_v": v0})

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, y)
        k2 = _deriv(x + 0.5 * dt * k1[0], y + 0.5 * dt * k1[1])
        k3 = _deriv(x + 0.5 * dt * k2[0], y + 0.5 * dt * k2[1])
        k4 = _deriv(x + dt * k3[0], y + dt * k3[1])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        v_cur = _invariant(x, y)
        max_invariant_error = max(max_invariant_error, abs(v_cur - v0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "prey": x,
                    "predator": y,
                    "invariant_v": v_cur,
                }
            )

    v_f = _invariant(x, y)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "prey": x,
        "predator": y,
        "initial_invariant_v": v0,
        "invariant_v": v_f,
        "max_invariant_error": max_invariant_error,
        "samples": samples,
    }
