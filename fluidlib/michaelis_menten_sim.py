"""Discrete-time RK4 simulation for Michaelis-Menten enzyme kinetics."""

from collections.abc import Callable
from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def substrate_product_walk(rate: Callable[[float], float], s_init: float, t_end: float, n_steps: int,
                           n_samples: int) -> tuple[float, float, float, list[dict[str, Any]]]:
    """🧪 RK4 walk of S → P at ``rate(S)`` from S0 = ``s_init``, P0 = 0.

    Returns the final S and P, the largest |S + P − S0| and the numbered observations.
    """
    dt = t_end / n_steps
    s = s_init
    p = 0.0
    max_mass_error = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "substrate": s, "product": p, "rate": rate(s)})

    for step in range(1, n_steps + 1):
        s, p = rk4_step(lambda _t, y: (-(r := rate(y[0])), r), (step - 1) * dt, (s, p), dt)

        max_mass_error = max(max_mass_error, abs((s + p) - s_init))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "substrate": s, "product": p, "rate": rate(s)})

    return s, p, max_mass_error, numbered_observations(samples)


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
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    s_init = validate_finite(s0, "s0", positive=True)
    vmax = validate_finite(v_max, "v_max", positive=True)
    km = validate_finite(k_m, "k_m", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    def _rate(sub: float) -> float:
        sub_clamped = max(sub, 0.0)
        return vmax * sub_clamped / (km + sub_clamped)

    s, p, max_mass_error, samples = substrate_product_walk(_rate, s_init, t_end, n_steps, n_samples)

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
