"""Discrete-time FTCS finite-difference simulation for 1D heat diffusion."""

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


def simulate_heat_diffusion_1d(
    duration_s: float = 200.0,
    steps: int = 2000,
    *,
    num_nodes: int = 31,
    length_m: float = 1.0,
    diffusivity_m2_s: float = 1.0e-4,
    t_amp_k: float = 100.0,
    mode_n: int = 1,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dT/dt = alpha * d^2T/dx^2 with T(0)=T(L)=0 via stable explicit FTCS."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    n_nodes = _validate_positive_int(num_nodes, "num_nodes")
    if n_nodes < 3:
        raise ValueError("num_nodes must be >= 3")
    length = _validate_finite(length_m, "length_m", positive=True)
    alpha = _validate_finite(diffusivity_m2_s, "diffusivity_m2_s", positive=True)
    amp = _validate_finite(t_amp_k, "t_amp_k")
    mode = _validate_positive_int(mode_n, "mode_n")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dx = length / (n_nodes - 1)
    dt = t_end / n_steps
    cfl = alpha * dt / (dx * dx)
    if cfl > 0.5:
        raise ValueError(f"explicit FTCS unstable (CFL={cfl:.4f} > 0.5); increase steps or decrease num_nodes")

    temp = [amp * math.sin((mode * math.pi * i) / (n_nodes - 1)) for i in range(n_nodes)]
    temp[0] = 0.0
    temp[-1] = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "peak_temperature_k": max(abs(v) for v in temp),
                "mean_temperature_k": sum(temp) / n_nodes,
            }
        )

    for step in range(1, n_steps + 1):
        new_temp = temp[:]
        for i in range(1, n_nodes - 1):
            new_temp[i] = temp[i] + cfl * (temp[i - 1] - 2.0 * temp[i] + temp[i + 1])
        temp = new_temp

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "peak_temperature_k": max(abs(v) for v in temp),
                    "mean_temperature_k": sum(temp) / n_nodes,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "cfl": cfl,
        "peak_temperature_k": max(abs(v) for v in temp),
        "mean_temperature_k": sum(temp) / n_nodes,
        "samples": samples,
    }
