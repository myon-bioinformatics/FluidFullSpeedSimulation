"""Discrete-time RK4 simulation for a two-stage RC ladder circuit."""

from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_two_stage_rc(
    duration_s: float = 0.01,
    steps: int = 2000,
    *,
    r1_ohm: float = 1000.0,
    c1_f: float = 1.0e-6,
    r2_ohm: float = 1000.0,
    c2_f: float = 1.0e-6,
    v_in: float = 5.0,
    v1_0: float = 0.0,
    v2_0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate RC ladder voltages and energy balance with shared RK4 steps.

    Require trace * dt <= 1, where trace = (1/R1 + 1/R2)/C1 + 1/(R2*C2).
    This conservative bound on the fastest decay is not an accuracy guarantee.
    Voltage and input work may have either sign.
    """
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    r1 = validate_finite(r1_ohm, "r1_ohm", positive=True)
    c1 = validate_finite(c1_f, "c1_f", positive=True)
    r2 = validate_finite(r2_ohm, "r2_ohm", positive=True)
    c2 = validate_finite(c2_f, "c2_f", positive=True)
    vin = validate_finite(v_in, "v_in")
    v1 = validate_finite(v1_0, "v1_0")
    v2 = validate_finite(v2_0, "v2_0")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    heat = 0.0
    w_in = 0.0
    e0 = validate_finite(0.5 * c1 * v1 * v1 + 0.5 * c2 * v2 * v2, "initial energy", nonnegative=True)
    cap_e = e0
    max_energy_error = 0.0
    if t_end > 0.0:
        dt = validate_finite(dt, "time step", positive=True)
        g1 = validate_finite(1.0 / r1, "first conductance")
        g2 = validate_finite(1.0 / r2, "second conductance")
        rate1 = validate_finite((g1 + g2) / c1, "first relaxation rate")
        rate2 = validate_finite(g2 / c2, "second relaxation rate")
        rate = validate_finite(rate1 + rate2, "RC relaxation bound")
        relaxation_step = validate_finite(rate * dt, "RK4 relaxation step")
        if relaxation_step > 1.0:
            raise ValueError("RK4 exceeds the conservative relaxation-step limit (trace * dt <= 1); increase steps")

    def _deriv(_time: float, state: tuple[float, ...]) -> tuple[float, float, float, float]:
        sv1, sv2 = state[:2]
        i1 = (vin - sv1) / r1
        i2 = (sv1 - sv2) / r2
        dv1 = (i1 - i2) / c1
        dv2 = i2 / c2
        p_heat = i1 * i1 * r1 + i2 * i2 * r2
        p_in = vin * i1
        return dv1, dv2, p_heat, p_in

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "v1_v": v1,
                "v2_v": v2,
                "joule_heat_j": heat,
                "input_work_j": w_in,
            }
        )

    for step in range(1, n_steps + 1):
        v1, v2, heat, w_in = rk4_step(_deriv, (step - 1) * dt, (v1, v2, heat, w_in), dt)

        cap_e = validate_finite(0.5 * c1 * v1 * v1 + 0.5 * c2 * v2 * v2, "capacitor energy", nonnegative=True)
        defect = validate_finite((cap_e + heat - w_in) - e0, "energy balance error")
        max_energy_error = max(max_energy_error, abs(defect))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "v1_v": v1,
                    "v2_v": v2,
                    "joule_heat_j": heat,
                    "input_work_j": w_in,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "v1_v": v1,
        "v2_v": v2,
        "capacitor_energy_j": cap_e,
        "joule_heat_j": heat,
        "input_work_j": w_in,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
