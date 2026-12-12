"""Discrete-time RK4 simulation for eddy-current braking of a conducting loop."""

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


def simulate_eddy_brake(
    duration_s: float = 2.0,
    steps: int = 2000,
    *,
    mass_kg: float = 0.1,
    resistance_ohm: float = 0.5,
    b_tesla: float = 1.0,
    width_m: float = 0.2,
    loop_length_m: float = 0.3,
    v0_mps: float = 2.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate conducting loop entry into a magnetic field via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    r = _validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    b = _validate_finite(b_tesla, "b_tesla", positive=True)
    w = _validate_finite(width_m, "width_m", positive=True)
    length = _validate_finite(loop_length_m, "loop_length_m", positive=True)
    v = _validate_finite(v0_mps, "v0_mps", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    bw = b * w
    k_drag = (bw * bw) / (m * r)
    dt = t_end / n_steps
    x = 0.0
    heat = 0.0
    e0 = 0.5 * m * v * v
    max_energy_error = 0.0

    def _deriv(sx: float, sv: float) -> tuple[float, float, float]:
        if 0.0 <= sx < length:
            acc = -k_drag * sv
            dh = (bw * bw * sv * sv) / r
        else:
            acc = 0.0
            dh = 0.0
        return sv, acc, dh

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "velocity_mps": v,
                "kinetic_energy_j": e0,
                "joule_heat_j": heat,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, v)
        k2 = _deriv(x + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1])
        k3 = _deriv(x + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1])
        k4 = _deriv(x + dt * k3[0], v + dt * k3[1])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        heat += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        ke = 0.5 * m * v * v
        max_energy_error = max(max_energy_error, abs((ke + heat) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "velocity_mps": v,
                    "kinetic_energy_j": ke,
                    "joule_heat_j": heat,
                }
            )

    ke_f = 0.5 * m * v * v
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x_m": x,
        "velocity_mps": v,
        "kinetic_energy_j": ke_f,
        "joule_heat_j": heat,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
