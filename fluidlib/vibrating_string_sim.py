"""Discrete-time Velocity Verlet simulation for a discrete N-bead vibrating string."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_vibrating_string(
    duration_s: float = 1.0,
    steps: int = 2000,
    *,
    num_masses: int = 16,
    bead_mass_kg: float = 0.01,
    tension_n: float = 10.0,
    spacing_m: float = 0.05,
    mode_n: int = 1,
    amplitude_m: float = 0.01,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate N-bead vibrating string with fixed ends via Velocity Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_beads = validate_positive_int(num_masses, "num_masses")
    m = validate_finite(bead_mass_kg, "bead_mass_kg", positive=True)
    tension = validate_finite(tension_n, "tension_n", positive=True)
    a = validate_finite(spacing_m, "spacing_m", positive=True)
    mode = validate_positive_int(mode_n, "mode_n")
    if mode > n_beads:
        raise ValueError("mode_n must be <= num_masses")
    amp = validate_finite(amplitude_m, "amplitude_m", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    k_eff = tension / (m * a)
    dt = t_end / n_steps
    y = [amp * math.sin((mode * math.pi * (i + 1)) / (n_beads + 1)) for i in range(n_beads)]
    v = [0.0] * n_beads

    def _accel(pos: list[float]) -> list[float]:
        acc = [0.0] * n_beads
        for i in range(n_beads):
            left = pos[i - 1] if i > 0 else 0.0
            right = pos[i + 1] if i + 1 < n_beads else 0.0
            acc[i] = k_eff * (left - 2.0 * pos[i] + right)
        return acc

    def _energy(pos: list[float], vel: list[float]) -> float:
        ke = 0.5 * m * sum(vi * vi for vi in vel)
        pe = 0.0
        prev = 0.0
        for yi in pos:
            diff = yi - prev
            pe += 0.5 * (tension / a) * diff * diff
            prev = yi
        pe += 0.5 * (tension / a) * (prev * prev)
        return ke + pe

    e0 = _energy(y, v)
    max_energy_error = 0.0
    mid_idx = n_beads // 2

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "mid_displacement_m": y[mid_idx],
                "total_energy_j": e0,
            }
        )

    acc = _accel(y)
    for step in range(1, n_steps + 1):
        for i in range(n_beads):
            y[i] = y[i] + v[i] * dt + 0.5 * acc[i] * dt * dt
        acc_new = _accel(y)
        for i in range(n_beads):
            v[i] = v[i] + 0.5 * (acc[i] + acc_new[i]) * dt
        acc = acc_new

        energy = _energy(y, v)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "mid_displacement_m": y[mid_idx],
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "mid_displacement_m": y[mid_idx],
        "initial_energy_j": e0,
        "total_energy_j": _energy(y, v),
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
