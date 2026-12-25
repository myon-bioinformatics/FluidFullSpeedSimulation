"""Discrete Euler acceptance for a leaky integrate-and-fire membrane.

Closed-form inter-spike solution lives in SciSeqInfSuites. Sigmoid / weighted
sum math lives in Aoi. Here we only step a discrete voltage and count spikes.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_lif_neuron(
    duration_s: float = 0.05,
    steps: int = 500,
    *,
    tau_m_s: float = 0.02,
    v_rest_v: float = -0.070,
    v_thresh_v: float = -0.055,
    v_reset_v: float = -0.070,
    resistance_ohm: float = 1.0e7,
    current_a: float = 2.0e-9,
    v0_v: float | None = None,
    sample_count: int = 8,
) -> dict[str, Any]:
    """Forward-Euler LIF with hard threshold reset (teaching acceptance)."""
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    tau = validate_finite(tau_m_s, "tau_m_s", positive=True)
    v_r = validate_finite(v_rest_v, "v_rest_v")
    v_th = validate_finite(v_thresh_v, "v_thresh_v")
    v_reset = validate_finite(v_reset_v, "v_reset_v")
    r = validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    i = validate_finite(current_a, "current_a")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if v_th <= v_r:
        raise ValueError("v_thresh_v must be greater than v_rest_v")
    v = v_r if v0_v is None else validate_finite(v0_v, "v0_v")

    dt = t_end / n_steps
    spikes = 0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []

    def _row(t: float, voltage: float, spike_count: int) -> dict[str, float]:
        return {
            "time_s": t,
            "voltage_v": voltage,
            "spike_count": float(spike_count),
        }

    if 0 in sample_idx:
        samples.append(_row(0.0, v, spikes))

    for step in range(1, n_steps + 1):
        # τ dV/dt = -(V - V_r) + R I
        dv = (-(v - v_r) + r * i) / tau
        v = v + dt * dv
        if v >= v_th:
            v = v_reset
            spikes += 1
        if step in sample_idx:
            samples.append(_row(step * dt, v, spikes))

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "spike_count": spikes,
        "final_voltage_v": v,
        "v_inf_v": v_r + r * i,
        "samples": numbered_observations(samples),
    }
