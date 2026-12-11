"""Discrete-time RK4 simulation for Michaelis-Menten enzyme kinetics."""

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


def simulate_michaelis_menten(
    duration_s: float = 2.0,
    steps: int = 1000,
    *,
    s0: float = 1.0,
    v_max: float = 0.5,
    k_m: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Michaelis-Menten substrate consumption and product formation via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    s_init = _validate_finite(s0, "s0", positive=True)
    vmax = _validate_finite(v_max, "v_max", positive=True)
    km = _validate_finite(k_m, "k_m", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    s = s_init
    p = 0.0
    max_mass_error = 0.0

    def _rate(sub: float) -> float:
        sub_clamped = max(sub, 0.0)
        return vmax * sub_clamped / (km + sub_clamped)

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "substrate": s,
                "product": p,
                "rate": _rate(s),
            }
        )

    for step in range(1, n_steps + 1):
        r1 = _rate(s)
        r2 = _rate(s - 0.5 * dt * r1)
        r3 = _rate(s - 0.5 * dt * r2)
        r4 = _rate(s - dt * r3)

        ds = -(dt / 6.0) * (r1 + 2.0 * r2 + 2.0 * r3 + r4)
        dp = -ds
        s += ds
        p += dp

        max_mass_error = max(max_mass_error, abs((s + p) - s_init))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "substrate": s,
                    "product": p,
                    "rate": _rate(s),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "substrate": s,
        "product": p,
        "rate": _rate(s),
        "initial_substrate": s_init,
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
