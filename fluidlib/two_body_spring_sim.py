"""Discrete-time Velocity Verlet simulation for two-body coupled spring oscillation."""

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


def simulate_two_body_spring(
    duration_s: float = 1.0,
    steps: int = 2000,
    *,
    m1_kg: float = 1.0,
    m2_kg: float = 2.0,
    spring_k: float = 18.0,
    x1_0_m: float = 0.0,
    x2_0_m: float = 1.2,
    natural_length_m: float = 1.0,
    v1_0_mps: float = 3.0,
    v2_0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Simulate a 1D two-body spring system using Velocity Verlet integration."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m1 = _validate_finite(m1_kg, "m1_kg", positive=True)
    m2 = _validate_finite(m2_kg, "m2_kg", positive=True)
    k = _validate_finite(spring_k, "spring_k", positive=True)
    x1 = _validate_finite(x1_0_m, "x1_0_m")
    x2 = _validate_finite(x2_0_m, "x2_0_m")
    l0 = _validate_finite(natural_length_m, "natural_length_m", nonnegative=True)
    v1 = _validate_finite(v1_0_mps, "v1_0_mps")
    v2 = _validate_finite(v2_0_mps, "v2_0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _state_metrics(px1: float, px2: float, pv1: float, pv2: float) -> tuple[float, float, float]:
        ext = (px2 - px1) - l0
        energy = 0.5 * m1 * pv1 * pv1 + 0.5 * m2 * pv2 * pv2 + 0.5 * k * ext * ext
        momentum = m1 * pv1 + m2 * pv2
        return ext, energy, momentum

    ext0, e0, p0 = _state_metrics(x1, x2, v1, v2)
    max_energy_error = 0.0
    max_momentum_error = 0.0
    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x1_m": x1,
                "x2_m": x2,
                "v1_mps": v1,
                "v2_mps": v2,
                "extension_m": ext0,
                "total_energy_j": e0,
                "momentum_kg_mps": p0,
            }
        )

    a1 = k * ext0 / m1
    a2 = -k * ext0 / m2

    for step in range(1, n_steps + 1):
        x1 = x1 + v1 * dt + 0.5 * a1 * dt * dt
        x2 = x2 + v2 * dt + 0.5 * a2 * dt * dt
        ext_new = (x2 - x1) - l0
        a1_new = k * ext_new / m1
        a2_new = -k * ext_new / m2
        v1 = v1 + 0.5 * (a1 + a1_new) * dt
        v2 = v2 + 0.5 * (a2 + a2_new) * dt
        a1, a2 = a1_new, a2_new

        ext, energy, momentum = _state_metrics(x1, x2, v1, v2)
        max_energy_error = max(max_energy_error, abs(energy - e0))
        max_momentum_error = max(max_momentum_error, abs(momentum - p0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x1_m": x1,
                    "x2_m": x2,
                    "v1_mps": v1,
                    "v2_mps": v2,
                    "extension_m": ext,
                    "total_energy_j": energy,
                    "momentum_kg_mps": momentum,
                }
            )

    ext_final, e_final, p_final = _state_metrics(x1, x2, v1, v2)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x1_m": x1,
        "x2_m": x2,
        "v1_mps": v1,
        "v2_mps": v2,
        "extension_m": ext_final,
        "initial_energy_j": e0,
        "total_energy_j": e_final,
        "max_energy_error_j": max_energy_error,
        "initial_momentum_kg_mps": p0,
        "momentum_kg_mps": p_final,
        "max_momentum_error_kg_mps": max_momentum_error,
        "samples": samples,
    }
