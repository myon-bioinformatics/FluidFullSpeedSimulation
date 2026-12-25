"""Discrete-time RK4 simulation for the FitzHugh-Nagumo excitable neuron model."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_fitzhugh_nagumo(
    duration_s: float = 100.0,
    steps: int = 4000,
    *,
    a: float = 0.7,
    b: float = 0.8,
    eps: float = 0.08,
    i_ext: float = 0.5,
    v0: float = -1.0,
    w0: float = -0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate FitzHugh-Nagumo excitable membrane dynamics via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a_val = validate_finite(a, "a")
    b_val = validate_finite(b, "b", positive=True)
    eps_val = validate_finite(eps, "eps", positive=True)
    i_val = validate_finite(i_ext, "i_ext")
    v = validate_finite(v0, "v0")
    w = validate_finite(w0, "w0")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    spike_count = 0

    def _deriv(sv: float, sw: float) -> tuple[float, float]:
        dv = sv - (sv**3) / 3.0 - sw + i_val
        dw = eps_val * (sv + a_val - b_val * sw)
        return dv, dw

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "v": v, "w": w})

    for step in range(1, n_steps + 1):
        v_prev = v
        v, w = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (v, w), dt)

        if v_prev < 0.0 <= v:
            spike_count += 1
        if step in sample_idx:
            samples.append({"time_s": step * dt, "v": v, "w": w})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "v": v,
        "w": w,
        "spike_count": spike_count,
        "samples": numbered_observations(samples),
    }
