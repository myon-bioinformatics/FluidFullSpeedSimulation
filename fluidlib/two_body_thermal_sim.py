"""Discrete-time RK4 simulation for two-body thermal contact and entropy production."""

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


def simulate_two_body_thermal(
    duration_s: float = 20.0,
    steps: int = 2000,
    *,
    c1_j_per_k: float = 100.0,
    c2_j_per_k: float = 200.0,
    conductance_w_per_k: float = 15.0,
    t1_0_k: float = 360.0,
    t2_0_k: float = 300.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-body conductive heat exchange and entropy production via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    c1 = _validate_finite(c1_j_per_k, "c1_j_per_k", positive=True)
    c2 = _validate_finite(c2_j_per_k, "c2_j_per_k", positive=True)
    cond = _validate_finite(conductance_w_per_k, "conductance_w_per_k", positive=True)
    t1_init = _validate_finite(t1_0_k, "t1_0_k", positive=True)
    t2_init = _validate_finite(t2_0_k, "t2_0_k", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    t1 = t1_init
    t2 = t2_init
    u0 = c1 * t1 + c2 * t2
    max_energy_error = 0.0

    def _deriv(st1: float, st2: float) -> tuple[float, float]:
        q_dot = cond * (st1 - st2)
        return -q_dot / c1, q_dot / c2

    def _entropy(st1: float, st2: float) -> float:
        return c1 * math.log(st1 / t1_init) + c2 * math.log(st2 / t2_init)

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "t1_k": t1,
                "t2_k": t2,
                "total_internal_energy_j": u0,
                "entropy_production_j_per_k": 0.0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(t1, t2)
        k2 = _deriv(t1 + 0.5 * dt * k1[0], t2 + 0.5 * dt * k1[1])
        k3 = _deriv(t1 + 0.5 * dt * k2[0], t2 + 0.5 * dt * k2[1])
        k4 = _deriv(t1 + dt * k3[0], t2 + dt * k3[1])

        t1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        t2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        u_cur = c1 * t1 + c2 * t2
        max_energy_error = max(max_energy_error, abs(u_cur - u0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "t1_k": t1,
                    "t2_k": t2,
                    "total_internal_energy_j": u_cur,
                    "entropy_production_j_per_k": _entropy(t1, t2),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "t1_k": t1,
        "t2_k": t2,
        "initial_internal_energy_j": u0,
        "total_internal_energy_j": c1 * t1 + c2 * t2,
        "max_energy_error_j": max_energy_error,
        "entropy_production_j_per_k": _entropy(t1, t2),
        "samples": samples,
    }
