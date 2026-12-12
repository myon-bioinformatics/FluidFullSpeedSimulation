"""Discrete-time Velocity Verlet simulation for 1D acoustic standing waves in a pipe."""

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


def simulate_acoustic_pipe_modes(
    duration_s: float = 0.01,
    steps: int = 2000,
    *,
    num_nodes: int = 41,
    length_m: float = 0.5,
    sound_speed_mps: float = 340.0,
    mode_n: int = 1,
    open_ends: int = 2,
    amplitude: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 1D acoustic wave equation in open-open or closed-open pipe via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    n_nodes = _validate_positive_int(num_nodes, "num_nodes")
    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")
    length = _validate_finite(length_m, "length_m", positive=True)
    cs = _validate_finite(sound_speed_mps, "sound_speed_mps", positive=True)
    mode = _validate_positive_int(mode_n, "mode_n")
    if isinstance(open_ends, bool) or open_ends not in (1, 2):
        raise ValueError("open_ends must be 1 or 2")
    amp = _validate_finite(amplitude, "amplitude")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dx = length / (n_nodes - 1)
    dt = t_end / n_steps
    courant = (cs * dt) / dx
    if courant >= 1.0:
        raise ValueError(f"Courant number {courant:.4f} >= 1.0; increase steps or decrease num_nodes")

    if open_ends == 2:
        p = [amp * math.sin((mode * math.pi * i) / (n_nodes - 1)) for i in range(n_nodes)]
        p[0] = 0.0
        p[-1] = 0.0
    else:
        p = [amp * math.cos(((2 * mode - 1) * math.pi * i) / (2.0 * (n_nodes - 1))) for i in range(n_nodes)]
        p[-1] = 0.0
    v = [0.0] * n_nodes
    inv_dx2 = (cs * cs) / (dx * dx)

    def _accel(arr: list[float]) -> list[float]:
        acc = [0.0] * n_nodes
        if open_ends == 1:
            acc[0] = inv_dx2 * (2.0 * (arr[1] - arr[0]))
        for i in range(1, n_nodes - 1):
            acc[i] = inv_dx2 * (arr[i - 1] - 2.0 * arr[i] + arr[i + 1])
        return acc

    def _energy(arr: list[float], vel: list[float]) -> float:
        ke = 0.5 * sum(vi * vi for vi in vel) * dx
        if open_ends == 1:
            ke -= 0.25 * vel[0] * vel[0] * dx
        pe = 0.5 * (cs * cs) * sum(((arr[i + 1] - arr[i]) / dx) ** 2 for i in range(n_nodes - 1)) * dx
        return ke + pe

    e0 = _energy(p, v)
    max_energy_error = 0.0
    probe_idx = n_nodes // 2 if open_ends == 2 else 0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "probe_pressure": p[probe_idx], "wave_energy": e0})

    acc = _accel(p)
    for step in range(1, n_steps + 1):
        for i in range(n_nodes):
            p[i] = p[i] + v[i] * dt + 0.5 * acc[i] * dt * dt
        if open_ends == 2:
            p[0] = 0.0
        p[-1] = 0.0
        acc_new = _accel(p)
        for i in range(n_nodes):
            v[i] = v[i] + 0.5 * (acc[i] + acc_new[i]) * dt
        if open_ends == 2:
            v[0] = 0.0
        v[-1] = 0.0
        acc = acc_new

        energy = _energy(p, v)
        max_energy_error = max(max_energy_error, abs(energy - e0))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "probe_pressure": p[probe_idx], "wave_energy": energy})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "courant": courant,
        "probe_pressure": p[probe_idx],
        "initial_energy": e0,
        "wave_energy": _energy(p, v),
        "max_energy_error": max_energy_error,
        "samples": samples,
    }
