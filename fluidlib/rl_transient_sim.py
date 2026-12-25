"""Discrete-time RK4 simulation for an RL series transient circuit."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_rl_transient(
    duration_s: float = 0.2,
    steps: int = 1000,
    *,
    resistance_ohm: float = 10.0,
    inductance_h: float = 0.5,
    emf_v: float = 12.0,
    i0_a: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate RL current, Joule heat, and EMF work with shared RK4 steps.

    Require (R / L) * dt <= 1 as a conservative relaxation-step bound, not
    an accuracy guarantee. Current and source work may have either sign.
    """
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    r = validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    l = validate_finite(inductance_h, "inductance_h", positive=True)
    emf = validate_finite(emf_v, "emf_v")
    curr = validate_finite(i0_a, "i0_a")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    heat = 0.0
    emf_work = 0.0
    e0 = validate_finite(0.5 * l * curr * curr, "initial energy", nonnegative=True)
    ind_e = e0
    max_energy_error = 0.0
    if t_end > 0.0:
        dt = validate_finite(dt, "time step", positive=True)
        rate = validate_finite(r / l, "RL relaxation rate")
        relaxation_step = validate_finite(rate * dt, "RK4 relaxation step")
        if relaxation_step > 1.0:
            raise ValueError("RK4 exceeds the conservative relaxation-step limit ((R / L) * dt <= 1); increase steps")

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float, float, float]:
        ci = state[0]
        di = (emf - r * ci) / l
        return di, r * ci * ci, emf * ci

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "current_a": curr,
                "inductor_energy_j": e0,
                "joule_heat_j": heat,
                "emf_work_j": emf_work,
            }
        )

    for step in range(1, n_steps + 1):
        curr, heat, emf_work = rk4_step(_deriv, (step - 1) * dt, (curr, heat, emf_work), dt)

        ind_e = validate_finite(0.5 * l * curr * curr, "inductor energy", nonnegative=True)
        defect = validate_finite((ind_e + heat - emf_work) - e0, "energy balance error")
        max_energy_error = max(max_energy_error, abs(defect))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "current_a": curr,
                    "inductor_energy_j": ind_e,
                    "joule_heat_j": heat,
                    "emf_work_j": emf_work,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "current_a": curr,
        "inductor_energy_j": ind_e,
        "joule_heat_j": heat,
        "emf_work_j": emf_work,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
