"""Discrete-time RK4 relaxation toward Donnan membrane equilibrium."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_donnan_relaxation(
    duration_s: float = 20.0,
    steps: int = 1000,
    *,
    permeability_per_s: float = 1.0,
    c_out_mol_l: float = 0.1,
    z_p_conc_eq_l: float = 0.05,
    m_in0_mol_l: float = 0.1,
    a_in0_mol_l: float = 0.05,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate electroneutral salt relaxation to Donnan equilibrium via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    perm = validate_finite(permeability_per_s, "permeability_per_s", positive=True)
    c_out = validate_finite(c_out_mol_l, "c_out_mol_l", positive=True)
    zp = validate_finite(z_p_conc_eq_l, "z_p_conc_eq_l", nonnegative=True)
    m_in = validate_finite(m_in0_mol_l, "m_in0_mol_l", positive=True)
    a_in = validate_finite(a_in0_mol_l, "a_in0_mol_l", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if abs((m_in - a_in) - zp) > 1e-9:
        raise ValueError("initial concentrations must satisfy electroneutrality m_in0 - a_in0 == z_p_conc_eq_l")

    dt = t_end / n_steps
    c_out_sq = validate_finite(c_out * c_out, "external concentration squared", positive=True)
    if t_end > 0.0:
        validate_finite(dt, "time step", positive=True)
        rate_bound = validate_finite(perm * (2.0 * max(a_in, c_out) + zp), "relaxation rate bound")
        if rate_bound * dt > 1.0:
            raise ValueError("RK4 exceeds the physical-stage limit; increase steps")
    max_charge_err = 0.0

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float, float]:
        m, a = (validate_finite(v, "RK4 concentration", positive=True) for v in state)
        flux = perm * (c_out_sq - m * a)
        return flux, flux

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "m_in_mol_l": m_in, "a_in_mol_l": a_in})

    for step in range(1, n_steps + 1):
        m_in, a_in = rk4_step(_deriv, (step - 1) * dt, (m_in, a_in), dt)
        validate_finite(m_in, "RK4 cation concentration", positive=True)
        validate_finite(a_in, "RK4 anion concentration", positive=True)
        max_charge_err = max(max_charge_err, abs((m_in - a_in) - zp))

        if step in sample_idx:
            samples.append({"time_s": step * dt, "m_in_mol_l": m_in, "a_in_mol_l": a_in})

    return {
        "m_in_mol_l": m_in,
        "a_in_mol_l": a_in,
        "donnan_ratio": m_in / c_out,
        "max_charge_balance_error": max_charge_err,
        "samples": numbered_observations(samples),
    }
