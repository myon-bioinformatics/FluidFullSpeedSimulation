"""Discrete-time RK4 simulation for a Monod chemostat bioreactor."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_chemostat(
    duration_s: float = 20.0,
    steps: int = 2000,
    *,
    dilution_rate: float = 0.3,
    s_in: float = 2.0,
    mu_max: float = 0.8,
    k_s: float = 0.4,
    yield_y: float = 0.5,
    s0: float = 1.5,
    x0: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Monod chemostat dynamics (S, X) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    d = validate_finite(dilution_rate, "dilution_rate", positive=True)
    sin = validate_finite(s_in, "s_in", positive=True)
    mumax = validate_finite(mu_max, "mu_max", positive=True)
    ks = validate_finite(k_s, "k_s", positive=True)
    y = validate_finite(yield_y, "yield_y", positive=True)
    s = validate_finite(s0, "s0", nonnegative=True)
    x = validate_finite(x0, "x0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(ss: float, sx: float) -> tuple[float, float]:
        mu = mumax * ss / (ks + ss) if ss > 0.0 else 0.0
        ds = d * (sin - ss) - (mu * sx) / y
        dx = (mu - d) * sx
        return ds, dx

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "substrate": s, "biomass": x})

    for step in range(1, n_steps + 1):
        s, x = rk4_step(lambda _t, s: _deriv(*s), (step - 1) * dt, (s, x), dt)

        if step in sample_idx:
            samples.append({"time_s": step * dt, "substrate": s, "biomass": x})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "substrate": s,
        "biomass": x,
        "samples": numbered_observations(samples),
    }
