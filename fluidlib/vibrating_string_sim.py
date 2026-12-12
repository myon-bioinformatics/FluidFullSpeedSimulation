"""Discrete-time Velocity Verlet simulation for a discrete N-bead vibrating string."""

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


def simulate_vibrating_string(
    duration_s: float = 1.0,
    steps: int = 2000,
    *,
    num_masses: int = 16,
    bead_mass_kg: float = 0.01,
    tension_n: float = 10.0,
    spacing_m: float = 0.05,
    mode_n: int = 1,
    amplitude_m: float = 0.01,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate N-bead vibrating string with fixed ends via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    n_beads = _validate_positive_int(num_masses, "num_masses")
    m = _validate_finite(bead_mass_kg, "bead_mass_kg", positive=True)
    tension = _validate_finite(tension_n, "tension_n", positive=True)
    a = _validate_finite(spacing_m, "spacing_m", positive=True)
    mode = _validate_positive_int(mode_n, "mode_n")
    if mode > n_beads:
        raise ValueError("mode_n must be <= num_masses")
    amp = _validate_finite(amplitude_m, "amplitude_m", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    k_eff = tension / (m * a)
    dt = t_end / n_steps
    y = [amp * math.sin((mode * math.pi * (i + 1)) / (n_beads + 1)) for i in range(n_beads)]
    v = [0.0] * n_beads

    def _accel(pos: list[float]) -> list[float]:
        acc = [0.0] * n_beads
        for i in range(n_beads):
            left = pos[i - 1] if i > 0 else 0.0
            right = pos[i + 1] if i + 1 < n_beads else 0.0
            acc[i] = k_eff * (left - 2.0 * pos[i] + right)
        return acc

    def _energy(pos: list[float], vel: list[float]) -> float:
        ke = 0.5 * m * sum(vi * vi for vi in vel)
        pe = 0.0
        prev = 0.0
        for yi in pos:
            diff = yi - prev
            pe += 0.5 * (tension / a) * diff * diff
            prev = yi
        pe += 0.5 * (tension / a) * (prev * prev)
        return ke + pe

    e0 = _energy(y, v)
    max_energy_error = 0.0
    mid_idx = n_beads // 2

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "mid_displacement_m": y[mid_idx],
                "total_energy_j": e0,
            }
        )

    acc = _accel(y)
    for step in range(1, n_steps + 1):
        for i in range(n_beads):
            y[i] = y[i] + v[i] * dt + 0.5 * acc[i] * dt * dt
        acc_new = _accel(y)
        for i in range(n_beads):
            v[i] = v[i] + 0.5 * (acc[i] + acc_new[i]) * dt
        acc = acc_new

        energy = _energy(y, v)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "mid_displacement_m": y[mid_idx],
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "mid_displacement_m": y[mid_idx],
        "initial_energy_j": e0,
        "total_energy_j": _energy(y, v),
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
