"""Discrete-time RK4 simulation for two-stage gene expression (mRNA + protein)."""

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


def simulate_gene_expression(
    duration_s: float = 20.0,
    steps: int = 2000,
    *,
    alpha_m: float = 2.0,
    gamma_m: float = 0.5,
    alpha_p: float = 3.0,
    gamma_p: float = 0.2,
    m0: float = 0.0,
    p0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-stage transcription/translation dynamics via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    am = _validate_finite(alpha_m, "alpha_m", nonnegative=True)
    gm = _validate_finite(gamma_m, "gamma_m", positive=True)
    ap = _validate_finite(alpha_p, "alpha_p", nonnegative=True)
    gp = _validate_finite(gamma_p, "gamma_p", positive=True)
    m_val = _validate_finite(m0, "m0", nonnegative=True)
    p_val = _validate_finite(p0, "p0", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(sm: float, sp: float) -> tuple[float, float]:
        return am - gm * sm, ap * sm - gp * sp

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "mrna": m_val, "protein": p_val})

    for step in range(1, n_steps + 1):
        k1 = _deriv(m_val, p_val)
        k2 = _deriv(m_val + 0.5 * dt * k1[0], p_val + 0.5 * dt * k1[1])
        k3 = _deriv(m_val + 0.5 * dt * k2[0], p_val + 0.5 * dt * k2[1])
        k4 = _deriv(m_val + dt * k3[0], p_val + dt * k3[1])

        m_val += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        p_val += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            samples.append({"time_s": step * dt, "mrna": m_val, "protein": p_val})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "mrna": m_val,
        "protein": p_val,
        "samples": samples,
    }
