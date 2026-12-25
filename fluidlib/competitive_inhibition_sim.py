"""Discrete-time RK4 simulation for competitive enzyme inhibition."""

from typing import Any

from .michaelis_menten_sim import substrate_product_walk
from .simulation_inputs import (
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

    def _rate(sub: float) -> float:
        sub_c = max(sub, 0.0)
        return (vmax * sub_c) / (km_app + sub_c)

    s, p, max_mass_error, samples = substrate_product_walk(_rate, s_init, t_end, n_steps, n_samples)

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "k_m_apparent": km_app,
        "substrate": s,
        "product": p,
        "rate": _rate(s),
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
