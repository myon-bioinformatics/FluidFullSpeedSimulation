"""Discrete-time Velocity Verlet simulation for two coupled symmetric oscillators."""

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


def simulate_coupled_modes(
    duration_s: float = 6.0,
    steps: int = 3000,
    *,
    mass_kg: float = 1.0,
    wall_k: float = 16.0,
    coupling_k: float = 1.0,
    x1_0_m: float = 1.0,
    x2_0_m: float = 0.0,
    v1_0_mps: float = 0.0,
    v2_0_mps: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two coupled symmetric oscillators via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    kw = _validate_finite(wall_k, "wall_k", positive=True)
    kc = _validate_finite(coupling_k, "coupling_k", nonnegative=True)
    x1 = _validate_finite(x1_0_m, "x1_0_m")
    x2 = _validate_finite(x2_0_m, "x2_0_m")
    v1 = _validate_finite(v1_0_mps, "v1_0_mps")
    v2 = _validate_finite(v2_0_mps, "v2_0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _accel(px1: float, px2: float) -> tuple[float, float]:
        a1 = (-kw * px1 - kc * (px1 - px2)) / m
        a2 = (-kw * px2 - kc * (px2 - px1)) / m
        return a1, a2

    def _energy(px1: float, px2: float, pv1: float, pv2: float) -> float:
        return (
            0.5 * m * (pv1 * pv1 + pv2 * pv2)
            + 0.5 * kw * (px1 * px1 + px2 * px2)
            + 0.5 * kc * ((px1 - px2) ** 2)
        )

    e0 = _energy(x1, x2, v1, v2)
    max_energy_error = 0.0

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
                "total_energy_j": e0,
            }
        )

    a1, a2 = _accel(x1, x2)
    for step in range(1, n_steps + 1):
        x1 = x1 + v1 * dt + 0.5 * a1 * dt * dt
        x2 = x2 + v2 * dt + 0.5 * a2 * dt * dt
        a1_new, a2_new = _accel(x1, x2)
        v1 = v1 + 0.5 * (a1 + a1_new) * dt
        v2 = v2 + 0.5 * (a2 + a2_new) * dt
        a1, a2 = a1_new, a2_new

        energy = _energy(x1, x2, v1, v2)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x1_m": x1,
                    "x2_m": x2,
                    "v1_mps": v1,
                    "v2_mps": v2,
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x1_m": x1,
        "x2_m": x2,
        "v1_mps": v1,
        "v2_mps": v2,
        "initial_energy_j": e0,
        "total_energy_j": _energy(x1, x2, v1, v2),
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
