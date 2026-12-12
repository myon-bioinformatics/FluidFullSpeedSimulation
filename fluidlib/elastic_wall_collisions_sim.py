"""Event-driven discrete-time simulation for elastic 2-body + rigid wall collisions."""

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


def simulate_elastic_wall_collisions(
    duration_s: float = 15.0,
    steps: int = 3000,
    *,
    big_mass_kg: float = 100.0,
    small_mass_kg: float = 1.0,
    x_big_0_m: float = 2.0,
    x_small_0_m: float = 1.0,
    v0_mps: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Simulate elastic 2-body + wall collisions with exact sub-step event resolution."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m_big = _validate_finite(big_mass_kg, "big_mass_kg", positive=True)
    m_small = _validate_finite(small_mass_kg, "small_mass_kg", positive=True)
    x_big = _validate_finite(x_big_0_m, "x_big_0_m", positive=True)
    x_small = _validate_finite(x_small_0_m, "x_small_0_m", positive=True)
    if x_big <= x_small:
        raise ValueError("x_big_0_m must be > x_small_0_m")
    v0 = _validate_finite(v0_mps, "v0_mps", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    v_big = -v0
    v_small = 0.0
    dt = t_end / n_steps
    collision_count = 0
    e0 = 0.5 * m_big * v_big * v_big + 0.5 * m_small * v_small * v_small
    max_energy_error = 0.0
    m_sum = m_big + m_small

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_small_m": x_small,
                "x_big_m": x_big,
                "v_small_mps": v_small,
                "v_big_mps": v_big,
                "kinetic_energy_j": e0,
                "collision_count": 0.0,
            }
        )

    for step in range(1, n_steps + 1):
        rem = dt
        while rem > 0.0:
            t_wall = -x_small / v_small if v_small < 0.0 else math.inf
            rel_v = v_small - v_big
            t_pair = (x_big - x_small) / rel_v if rel_v > 0.0 else math.inf
            t_next = min(rem, t_wall, t_pair)

            x_small += v_small * t_next
            x_big += v_big * t_next
            rem -= t_next

            if t_next == t_wall and t_wall <= rem + t_next:
                x_small = 0.0
                v_small = -v_small
                collision_count += 1
            elif t_next == t_pair and t_pair <= rem + t_next:
                x_small = x_big
                new_v_small = ((m_small - m_big) * v_small + 2.0 * m_big * v_big) / m_sum
                new_v_big = ((m_big - m_small) * v_big + 2.0 * m_small * v_small) / m_sum
                v_small, v_big = new_v_small, new_v_big
                collision_count += 1

        ke = 0.5 * m_big * v_big * v_big + 0.5 * m_small * v_small * v_small
        max_energy_error = max(max_energy_error, abs(ke - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_small_m": x_small,
                    "x_big_m": x_big,
                    "v_small_mps": v_small,
                    "v_big_mps": v_big,
                    "kinetic_energy_j": ke,
                    "collision_count": float(collision_count),
                }
            )

    ke_f = 0.5 * m_big * v_big * v_big + 0.5 * m_small * v_small * v_small
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_small_m": x_small,
        "x_big_m": x_big,
        "v_small_mps": v_small,
        "v_big_mps": v_big,
        "collision_count": collision_count,
        "initial_energy_j": e0,
        "kinetic_energy_j": ke_f,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
