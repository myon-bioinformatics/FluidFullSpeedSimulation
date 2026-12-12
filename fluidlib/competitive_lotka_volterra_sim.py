"""Discrete-time RK4 simulation for two-species competitive Lotka-Volterra dynamics."""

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


def simulate_competitive_lotka_volterra(
    duration_s: float = 30.0,
    steps: int = 1500,
    *,
    r1: float = 0.6,
    r2: float = 0.5,
    k1: float = 100.0,
    k2: float = 80.0,
    alpha12: float = 0.5,
    alpha21: float = 0.4,
    n1_0: float = 20.0,
    n2_0: float = 20.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-species Lotka-Volterra competition via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    rate1 = _validate_finite(r1, "r1", positive=True)
    rate2 = _validate_finite(r2, "r2", positive=True)
    cap1 = _validate_finite(k1, "k1", positive=True)
    cap2 = _validate_finite(k2, "k2", positive=True)
    a12 = _validate_finite(alpha12, "alpha12", nonnegative=True)
    a21 = _validate_finite(alpha21, "alpha21", nonnegative=True)
    n1 = _validate_finite(n1_0, "n1_0", nonnegative=True)
    n2 = _validate_finite(n2_0, "n2_0", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(sn1: float, sn2: float) -> tuple[float, float]:
        dn1 = rate1 * sn1 * (1.0 - (sn1 + a12 * sn2) / cap1)
        dn2 = rate2 * sn2 * (1.0 - (sn2 + a21 * sn1) / cap2)
        return dn1, dn2

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "n1": n1, "n2": n2})

    for step in range(1, n_steps + 1):
        d1 = _deriv(n1, n2)
        d2 = _deriv(n1 + 0.5 * dt * d1[0], n2 + 0.5 * dt * d1[1])
        d3 = _deriv(n1 + 0.5 * dt * d2[0], n2 + 0.5 * dt * d2[1])
        d4 = _deriv(n1 + dt * d3[0], n2 + dt * d3[1])

        n1 += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        n2 += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])

        if step in sample_idx:
            samples.append({"time_s": step * dt, "n1": n1, "n2": n2})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "n1": n1,
        "n2": n2,
        "samples": samples,
    }
