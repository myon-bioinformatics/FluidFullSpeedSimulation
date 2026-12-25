"""Discrete-time RK4 simulation for weak monoprotic acid ionization relaxation."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_weak_acid_relaxation(
    duration_s: float = 1.0e-4,
    steps: int = 1000,
    *,
    concentration_m: float = 0.1,
    k_a: float = 1.8e-5,
    k_recombine: float = 1.0e10,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate HA <-> H+ + A- proton-transfer kinetics toward equilibrium via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    ca = validate_finite(concentration_m, "concentration_m", positive=True)
    ka = validate_finite(k_a, "k_a", positive=True)
    k_rec = validate_finite(k_recombine, "k_recombine", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    k_diss = k_rec * ka
    dt = t_end / n_steps
    ha = ca
    h_plus = 0.0
    a_minus = 0.0
    max_mass_error = 0.0

    def _deriv(sha: float, sh: float, sa: float) -> tuple[float, float, float]:
        rate = k_diss * sha - k_rec * sh * sa
        return -rate, rate, rate

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "ha_m": ha, "h_plus_m": h_plus, "a_minus_m": a_minus})

    for step in range(1, n_steps + 1):
        d1 = _deriv(ha, h_plus, a_minus)
        d2 = _deriv(ha + 0.5 * dt * d1[0], h_plus + 0.5 * dt * d1[1], a_minus + 0.5 * dt * d1[2])
        d3 = _deriv(ha + 0.5 * dt * d2[0], h_plus + 0.5 * dt * d2[1], a_minus + 0.5 * dt * d2[2])
        d4 = _deriv(ha + dt * d3[0], h_plus + dt * d3[1], a_minus + dt * d3[2])

        ha += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        h_plus += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])
        a_minus += (dt / 6.0) * (d1[2] + 2.0 * d2[2] + 2.0 * d3[2] + d4[2])

        max_mass_error = max(max_mass_error, abs((ha + a_minus) - ca))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "ha_m": ha,
                    "h_plus_m": h_plus,
                    "a_minus_m": a_minus,
                }
            )

    ph = -math.log10(max(h_plus, 1e-16))
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "ha_m": ha,
        "h_plus_m": h_plus,
        "a_minus_m": a_minus,
        "ph": ph,
        "max_mass_error_m": max_mass_error,
        "samples": numbered_observations(samples),
    }
