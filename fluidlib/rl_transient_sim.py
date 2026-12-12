"""Discrete-time RK4 simulation for an RL series transient circuit."""

from typing import Any

from .simulation_inputs import (
    validate_finite, validate_positive_int, validate_nonnegative_int, sample_indices,
)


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
    """Integrate RL series transient current, Joule heat, and EMF work via RK4."""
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
    e0 = 0.5 * l * curr * curr
    max_energy_error = 0.0

    def _deriv(ci: float) -> tuple[float, float, float]:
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
        k1 = _deriv(curr)
        k2 = _deriv(curr + 0.5 * dt * k1[0])
        k3 = _deriv(curr + 0.5 * dt * k2[0])
        k4 = _deriv(curr + dt * k3[0])

        curr += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        heat += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        emf_work += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        ind_e = 0.5 * l * curr * curr
        max_energy_error = max(max_energy_error, abs((ind_e + heat - emf_work) - e0))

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
        "inductor_energy_j": 0.5 * l * curr * curr,
        "joule_heat_j": heat,
        "emf_work_j": emf_work,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
