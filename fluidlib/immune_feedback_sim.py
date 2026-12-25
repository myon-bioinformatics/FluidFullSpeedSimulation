"""Discrete-time RK4 simulation for immune cell-cytokine inflammatory feedback."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_immune_cytokine_feedback(
    duration_h: float = 24.0,
    steps: int = 1200,
    *,
    antigen_drive: float = 0.2,
    feedback_gain: float = 1.5,
    k_half: float = 1.0,
    d_effector: float = 0.5,
    cytokine_secretion: float = 1.0,
    d_cytokine: float = 0.8,
    e0: float = 0.1,
    c0: float = 0.1,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate effector immune cell E(t) and cytokine C(t) positive feedback via RK4."""
    t_end = validate_finite(duration_h, "duration_h", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a_drive = validate_finite(antigen_drive, "antigen_drive", nonnegative=True)
    r_gain = validate_finite(feedback_gain, "feedback_gain", nonnegative=True)
    k_h = validate_finite(k_half, "k_half", positive=True)
    d_e = validate_finite(d_effector, "d_effector", positive=True)
    sigma = validate_finite(cytokine_secretion, "cytokine_secretion", positive=True)
    d_c = validate_finite(d_cytokine, "d_cytokine", positive=True)
    e = validate_finite(e0, "e0", nonnegative=True)
    c = validate_finite(c0, "c0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    peak_c = c

    def _deriv(ce: float, cc: float) -> tuple[float, float]:
        de = a_drive + r_gain * cc / (k_h + cc) - d_e * ce
        dc = sigma * ce - d_c * cc
        return de, dc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_h": 0.0, "effector": e, "cytokine": c})

    for step in range(1, n_steps + 1):
        k1 = _deriv(e, c)
        k2 = _deriv(e + 0.5 * dt * k1[0], c + 0.5 * dt * k1[1])
        k3 = _deriv(e + 0.5 * dt * k2[0], c + 0.5 * dt * k2[1])
        k4 = _deriv(e + dt * k3[0], c + dt * k3[1])

        e += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        c += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        peak_c = max(peak_c, c)

        if step in sample_idx:
            samples.append({"time_h": step * dt, "effector": e, "cytokine": c})

    return {
        "effector": e,
        "cytokine": c,
        "peak_cytokine": peak_c,
        "samples": numbered_observations(samples),
    }
