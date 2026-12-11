"""Discrete-time RK4 simulation for a Leaky Integrate-and-Fire (LIF) neuron."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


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
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    c_m = _validate_finite(c_m_f, "c_m_f", positive=True)
    g_l = _validate_finite(g_l_s, "g_l_s", positive=True)
    v_rest = _validate_finite(v_rest_v, "v_rest_v")
    v_reset = _validate_finite(v_reset_v, "v_reset_v")
    v_th = _validate_finite(v_th_v, "v_th_v")
    if v_th <= v_reset:
        raise ValueError("v_th_v must be > v_reset_v")
    i_ext = _validate_finite(i_ext_a, "i_ext_a")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    v = v_reset
    spike_times: list[float] = []

    def _dvdt(v_val: float) -> float:
        return (-g_l * (v_val - v_rest) + i_ext) / c_m

    sample_idx = _sample_indices(n_steps, n_samples)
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
        "samples": samples,
    }
