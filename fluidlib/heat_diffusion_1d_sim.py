"""Discrete-time FTCS finite-difference simulation for 1D heat diffusion."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_heat_diffusion_1d(
    duration_s: float = 200.0,
    steps: int = 2000,
    *,
    num_nodes: int = 31,
    length_m: float = 1.0,
    diffusivity_m2_s: float = 1.0e-4,
    t_amp_k: float = 100.0,
    mode_n: int = 1,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dT/dt = alpha * d^2T/dx^2 with T(0)=T(L)=0 via stable explicit FTCS."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_nodes = validate_positive_int(num_nodes, "num_nodes")
    if n_nodes < 3:
        raise ValueError("num_nodes must be >= 3")
    length = validate_finite(length_m, "length_m", positive=True)
    alpha = validate_finite(diffusivity_m2_s, "diffusivity_m2_s", positive=True)
    amp = validate_finite(t_amp_k, "t_amp_k")
    mode = validate_positive_int(mode_n, "mode_n")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dx = length / (n_nodes - 1)
    dt = t_end / n_steps
    cfl = alpha * dt / (dx * dx)
    if cfl > 0.5:
        raise ValueError(f"explicit FTCS unstable (CFL={cfl:.4f} > 0.5); increase steps or decrease num_nodes")

    temp = [amp * math.sin((mode * math.pi * i) / (n_nodes - 1)) for i in range(n_nodes)]
    temp[0] = 0.0
    temp[-1] = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "peak_temperature_k": max(abs(v) for v in temp),
                "mean_temperature_k": sum(temp) / n_nodes,
            }
        )

    for step in range(1, n_steps + 1):
        new_temp = temp[:]
        for i in range(1, n_nodes - 1):
            new_temp[i] = temp[i] + cfl * (temp[i - 1] - 2.0 * temp[i] + temp[i + 1])
        temp = new_temp

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "peak_temperature_k": max(abs(v) for v in temp),
                    "mean_temperature_k": sum(temp) / n_nodes,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "cfl": cfl,
        "peak_temperature_k": max(abs(v) for v in temp),
        "mean_temperature_k": sum(temp) / n_nodes,
        "samples": numbered_observations(samples),
    }
