"""Discrete-time RK4 simulation for competitive enzyme inhibition."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_competitive_inhibition(
    duration_s: float = 3.0,
    steps: int = 1000,
    *,
    s0: float = 1.0,
    v_max: float = 1.0,
    k_m: float = 0.2,
    inhibitor: float = 0.5,
    k_i: float = 0.25,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate competitively inhibited Michaelis-Menten kinetics via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    s_init = validate_finite(s0, "s0", positive=True)
    vmax = validate_finite(v_max, "v_max", positive=True)
    km = validate_finite(k_m, "k_m", positive=True)
    inh = validate_finite(inhibitor, "inhibitor", nonnegative=True)
    ki = validate_finite(k_i, "k_i", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    km_app = km * (1.0 + inh / ki)
    dt = t_end / n_steps
    s = s_init
    p = 0.0
    max_mass_error = 0.0

    def _rate(sub: float) -> float:
        sub_c = max(sub, 0.0)
        return (vmax * sub_c) / (km_app + sub_c)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "substrate": s, "product": p, "rate": _rate(s)})

    for step in range(1, n_steps + 1):
        r1 = _rate(s)
        r2 = _rate(s - 0.5 * dt * r1)
        r3 = _rate(s - 0.5 * dt * r2)
        r4 = _rate(s - dt * r3)

        ds = -(dt / 6.0) * (r1 + 2.0 * r2 + 2.0 * r3 + r4)
        s += ds
        p -= ds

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
        "k_m_apparent": km_app,
        "substrate": s,
        "product": p,
        "rate": _rate(s),
        "max_mass_error": max_mass_error,
        "samples": numbered_observations(samples),
    }
