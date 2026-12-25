"""Discrete-time RK4 simulation for a Leaky Integrate-and-Fire (LIF) neuron."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_lif_neuron(
    duration_s: float = 0.2,
    steps: int = 4000,
    *,
    c_m_f: float = 1.0e-9,
    g_l_s: float = 5.0e-8,
    v_rest_v: float = -0.07,
    v_reset_v: float = -0.07,
    v_th_v: float = -0.05,
    i_ext_a: float = 1.5e-9,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Leaky Integrate-and-Fire membrane potential with spike resets via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    c_m = validate_finite(c_m_f, "c_m_f", positive=True)
    g_l = validate_finite(g_l_s, "g_l_s", positive=True)
    v_rest = validate_finite(v_rest_v, "v_rest_v")
    v_reset = validate_finite(v_reset_v, "v_reset_v")
    v_th = validate_finite(v_th_v, "v_th_v")
    if v_th <= v_reset:
        raise ValueError("v_th_v must be > v_reset_v")
    i_ext = validate_finite(i_ext_a, "i_ext_a")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    v = v_reset
    spike_times: list[float] = []

    def _dvdt(v_val: float) -> float:
        return (-g_l * (v_val - v_rest) + i_ext) / c_m

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "voltage_v": v, "spike_count": 0.0})

    for step in range(1, n_steps + 1):
        k1 = _dvdt(v)
        k2 = _dvdt(v + 0.5 * dt * k1)
        k3 = _dvdt(v + 0.5 * dt * k2)
        k4 = _dvdt(v + dt * k3)
        v_next = v + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        if v_next >= v_th:
            frac = (v_th - v) / max(v_next - v, 1e-18)
            t_spike = (step - 1 + frac) * dt
            spike_times.append(t_spike)
            v = v_reset
        else:
            v = v_next

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "voltage_v": v,
                    "spike_count": float(len(spike_times)),
                }
            )

    firing_rate = len(spike_times) / t_end if t_end > 0.0 else 0.0
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "voltage_v": v,
        "spike_count": len(spike_times),
        "spike_times_s": spike_times,
        "firing_rate_hz": firing_rate,
        "samples": numbered_observations(samples),
    }
