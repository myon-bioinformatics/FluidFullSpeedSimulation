"""Discrete-time RK4 simulation for two-compartment pharmacokinetics."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_two_compartment_pk(
    duration_h: float = 12.0,
    steps: int = 1200,
    *,
    dose_mg: float = 100.0,
    k12_per_h: float = 0.4,
    k21_per_h: float = 0.2,
    ke_per_h: float = 0.3,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate central A1(t), peripheral A2(t), eliminated Ae(t), and AUC via RK4."""
    t_end = validate_finite(duration_h, "duration_h", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a1 = validate_finite(dose_mg, "dose_mg", nonnegative=True)
    k12 = validate_finite(k12_per_h, "k12_per_h", nonnegative=True)
    k21 = validate_finite(k21_per_h, "k21_per_h", nonnegative=True)
    ke = validate_finite(ke_per_h, "ke_per_h", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    a2 = 0.0
    a_elim = 0.0
    auc = 0.0
    dose0 = a1
    dt = t_end / n_steps
    max_err = 0.0

    def _deriv(c1: float, c2: float) -> tuple[float, float, float, float]:
        elim_rate = ke * c1
        da1 = -k12 * c1 + k21 * c2 - elim_rate
        da2 = k12 * c1 - k21 * c2
        return da1, da2, elim_rate, c1

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_h": 0.0, "central_mg": a1, "peripheral_mg": a2, "eliminated_mg": a_elim})

    for step in range(1, n_steps + 1):
        k1 = _deriv(a1, a2)
        k2 = _deriv(a1 + 0.5 * dt * k1[0], a2 + 0.5 * dt * k1[1])
        k3 = _deriv(a1 + 0.5 * dt * k2[0], a2 + 0.5 * dt * k2[1])
        k4 = _deriv(a1 + dt * k3[0], a2 + dt * k3[1])

        a1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        a2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        a_elim += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        auc += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        max_err = max(max_err, abs((a1 + a2 + a_elim) - dose0))
        if step in sample_idx:
            samples.append(
                {"time_h": step * dt, "central_mg": a1, "peripheral_mg": a2, "eliminated_mg": a_elim}
            )

    return {
        "central_mg": a1,
        "peripheral_mg": a2,
        "eliminated_mg": a_elim,
        "auc_mg_h": auc,
        "max_mass_balance_error": max_err,
        "samples": numbered_observations(samples),
    }
