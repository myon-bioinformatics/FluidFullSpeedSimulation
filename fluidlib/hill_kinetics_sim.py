"""Discrete-time RK4 simulation for cooperative Hill enzyme kinetics."""

from typing import Any

from .michaelis_menten_sim import substrate_product_walk
from .simulation_inputs import (
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_hill_kinetics(
    duration_s: float = 2.0,
    steps: int = 1000,
    *,
    s0: float = 1.0,
    v_max: float = 1.0,
    k_half: float = 0.5,
    hill_n: float = 2.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dS/dt = -V_max * S^n / (K^n + S^n) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    s_init = validate_finite(s0, "s0", positive=True)
    vmax = validate_finite(v_max, "v_max", positive=True)
    kh = validate_finite(k_half, "k_half", positive=True)
    n = validate_finite(hill_n, "hill_n", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    kh_n = kh**n

    def _rate(sub: float) -> float:
        if sub <= 0.0:
            return 0.0
        s_n = sub**n
        return vmax * (s_n / (kh_n + s_n))

    s, p, max_mass_error, samples = substrate_product_walk(_rate, s_init, t_end, n_steps, n_samples)

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "substrate": s,
        "product": p,
        "rate": _rate(s),
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
