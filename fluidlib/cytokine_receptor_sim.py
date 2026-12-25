"""Discrete-time RK4 simulation for cytokine-receptor binding, release, and turnover."""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_cytokine_receptor_kinetics(
    duration_s: float = 40.0,
    steps: int = 2000,
    *,
    production_rate: float = 0.5,
    plasma_clearance_rate: float = 0.05,
    internalization_rate: float = 0.12,
    k_on: float = 0.2,
    k_off: float = 0.4,
    r_total: float = 10.0,
    c0: float = 0.0,
    cr0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate free cytokine C(t), complex CR(t), and cumulative binding events via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    prod = validate_finite(production_rate, "production_rate", nonnegative=True)
    delta = validate_finite(plasma_clearance_rate, "plasma_clearance_rate", nonnegative=True)
    kint = validate_finite(internalization_rate, "internalization_rate", nonnegative=True)
    kon = validate_finite(k_on, "k_on", positive=True)
    koff = validate_finite(k_off, "k_off", nonnegative=True)
    rtot = validate_finite(r_total, "r_total", positive=True)
    c = validate_finite(c0, "c0", nonnegative=True)
    cr = validate_finite(cr0, "cr0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if cr > rtot:
        raise ValueError("cr0 must be <= r_total")

    dt = t_end / n_steps
    binding_events = 0.0
    max_bound_err = 0.0

    def _deriv(fc: float, comp: float) -> tuple[float, float, float]:
        r_free = rtot - comp
        assoc = kon * fc * r_free
        dissoc = koff * comp
        # Total receptor pool stays constant (recycled after internalization)
        dc = prod - delta * fc - assoc + dissoc
        dcr = assoc - dissoc - kint * comp
        return dc, dcr, assoc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "free_cytokine": c,
                "complex": cr,
                "binding_events": binding_events,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(c, cr)
        k2 = _deriv(c + 0.5 * dt * k1[0], cr + 0.5 * dt * k1[1])
        k3 = _deriv(c + 0.5 * dt * k2[0], cr + 0.5 * dt * k2[1])
        k4 = _deriv(c + dt * k3[0], cr + dt * k3[1])

        c += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        cr += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        binding_events += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        if cr < 0.0:
            max_bound_err = max(max_bound_err, -cr)
        elif cr > rtot:
            max_bound_err = max(max_bound_err, cr - rtot)

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "free_cytokine": c,
                    "complex": cr,
                    "binding_events": binding_events,
                }
            )

    return {
        "free_cytokine": c,
        "complex": cr,
        "receptor_occupancy": cr / rtot,
        "cumulative_binding_events": binding_events,
        "max_receptor_bound_error": max_bound_err,
        "samples": numbered_observations(samples),
    }
