"""Discrete-time RK4 simulation for an RL series transient circuit."""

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
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    r = _validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    l = _validate_finite(inductance_h, "inductance_h", positive=True)
    emf = _validate_finite(emf_v, "emf_v")
    curr = _validate_finite(i0_a, "i0_a")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    heat = 0.0
    emf_work = 0.0
    e0 = 0.5 * l * curr * curr
    max_energy_error = 0.0

    def _deriv(ci: float) -> tuple[float, float, float]:
        di = (emf - r * ci) / l
        return di, r * ci * ci, emf * ci

    sample_idx = _sample_indices(n_steps, n_samples)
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
