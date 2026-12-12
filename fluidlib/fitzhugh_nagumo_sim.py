"""Discrete-time RK4 simulation for the FitzHugh-Nagumo excitable neuron model."""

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


def simulate_fitzhugh_nagumo(
    duration_s: float = 100.0,
    steps: int = 4000,
    *,
    a: float = 0.7,
    b: float = 0.8,
    eps: float = 0.08,
    i_ext: float = 0.5,
    v0: float = -1.0,
    w0: float = -0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate FitzHugh-Nagumo excitable membrane dynamics via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    a_val = _validate_finite(a, "a")
    b_val = _validate_finite(b, "b", positive=True)
    eps_val = _validate_finite(eps, "eps", positive=True)
    i_val = _validate_finite(i_ext, "i_ext")
    v = _validate_finite(v0, "v0")
    w = _validate_finite(w0, "w0")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    spike_count = 0

    def _deriv(sv: float, sw: float) -> tuple[float, float]:
        dv = sv - (sv**3) / 3.0 - sw + i_val
        dw = eps_val * (sv + a_val - b_val * sw)
        return dv, dw

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "v": v, "w": w})

    for step in range(1, n_steps + 1):
        v_prev = v
        k1 = _deriv(v, w)
        k2 = _deriv(v + 0.5 * dt * k1[0], w + 0.5 * dt * k1[1])
        k3 = _deriv(v + 0.5 * dt * k2[0], w + 0.5 * dt * k2[1])
        k4 = _deriv(v + dt * k3[0], w + dt * k3[1])

        v += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        w += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if v_prev < 0.0 <= v:
            spike_count += 1
        if step in sample_idx:
            samples.append({"time_s": step * dt, "v": v, "w": w})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "v": v,
        "w": w,
        "spike_count": spike_count,
        "samples": samples,
    }
