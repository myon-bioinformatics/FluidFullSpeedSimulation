"""Discrete-time RK4 simulation for consecutive first-order reactions A -> B -> C."""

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


def simulate_consecutive_reaction(
    duration_s: float = 3.0,
    steps: int = 1000,
    *,
    a0: float = 1.0,
    k1: float = 0.8,
    k2: float = 0.3,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate A -> B -> C consecutive first-order kinetics via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    init_a = _validate_finite(a0, "a0", positive=True)
    rate1 = _validate_finite(k1, "k1", positive=True)
    rate2 = _validate_finite(k2, "k2", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    a_conc = init_a
    b_conc = 0.0
    c_conc = 0.0
    max_mass_error = 0.0

    def _deriv(sa: float, sb: float) -> tuple[float, float, float]:
        da = -rate1 * sa
        db = rate1 * sa - rate2 * sb
        dc = rate2 * sb
        return da, db, dc

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "a": a_conc, "b": b_conc, "c": c_conc})

    for step in range(1, n_steps + 1):
        d1 = _deriv(a_conc, b_conc)
        d2 = _deriv(a_conc + 0.5 * dt * d1[0], b_conc + 0.5 * dt * d1[1])
        d3 = _deriv(a_conc + 0.5 * dt * d2[0], b_conc + 0.5 * dt * d2[1])
        d4 = _deriv(a_conc + dt * d3[0], b_conc + dt * d3[1])

        a_conc += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        b_conc += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        c_conc += (dt / 6.0) * (d1[2] + 2.0 * d2[2] + 2.0 * d3[2] + d4[2])

        max_mass_error = max(max_mass_error, abs((a_conc + b_conc + c_conc) - init_a))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "a": a_conc,
                    "b": b_conc,
                    "c": c_conc,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "a": a_conc,
        "b": b_conc,
        "c": c_conc,
        "initial_a": init_a,
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
