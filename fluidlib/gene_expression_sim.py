"""Discrete-time RK4 simulation for two-stage gene expression (mRNA + protein)."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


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
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    am = validate_finite(alpha_m, "alpha_m", nonnegative=True)
    gm = validate_finite(gamma_m, "gamma_m", positive=True)
    ap = validate_finite(alpha_p, "alpha_p", nonnegative=True)
    gp = validate_finite(gamma_p, "gamma_p", positive=True)
    m_val = validate_finite(m0, "m0", nonnegative=True)
    p_val = validate_finite(p0, "p0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(sm: float, sp: float) -> tuple[float, float]:
        return am - gm * sm, ap * sm - gp * sp

    sample_idx = sample_indices(n_steps, n_samples)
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
        "samples": numbered_observations(samples),
    }
