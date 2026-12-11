"""Discrete-time RK4 simulation for conducting rod on rails with capacitor and resistor."""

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


def simulate_conductor_rail_capacitor(
    duration_s: float = 1.0,
    steps: int = 2000,
    *,
    mass_kg: float = 0.2,
    b_tesla: float = 0.5,
    length_m: float = 0.4,
    resistance_ohm: float = 2.0,
    capacitance_f: float = 0.5,
    v0_mps: float = 5.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate rod velocity, capacitor charge, and Joule heat using RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m = _validate_finite(mass_kg, "mass_kg", positive=True)
    b = _validate_finite(b_tesla, "b_tesla", positive=True)
    length = _validate_finite(length_m, "length_m", positive=True)
    r = _validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    c = _validate_finite(capacitance_f, "capacitance_f", positive=True)
    v0 = _validate_finite(v0_mps, "v0_mps")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    bl = b * length
    dt = t_end / n_steps

    v = v0
    q = 0.0
    heat = 0.0
    e0 = 0.5 * m * v0 * v0
    max_energy_error = 0.0

    def _deriv(vel: float, charge: float) -> tuple[float, float, float]:
        current = (bl * vel - charge / c) / r
        dv = -(bl * current) / m
        dq = current
        dh = r * current * current
        return dv, dq, dh

    def _metrics(vel: float, charge: float, h: float) -> tuple[float, float, float, float]:
        current = (bl * vel - charge / c) / r
        ke = 0.5 * m * vel * vel
        cap_e = 0.5 * charge * charge / c
        total_e = ke + cap_e + h
        return current, ke, cap_e, total_e

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        i0, ke0, ce0, te0 = _metrics(v, q, heat)
        samples.append(
            {
                "time_s": 0.0,
                "velocity_mps": v,
                "charge_c": q,
                "current_a": i0,
                "kinetic_energy_j": ke0,
                "capacitor_energy_j": ce0,
                "joule_heat_j": heat,
                "total_energy_j": te0,
            }
        )

    for step in range(1, n_steps + 1):
        k1_v, k1_q, k1_h = _deriv(v, q)
        k2_v, k2_q, k2_h = _deriv(v + 0.5 * dt * k1_v, q + 0.5 * dt * k1_q)
        k3_v, k3_q, k3_h = _deriv(v + 0.5 * dt * k2_v, q + 0.5 * dt * k2_q)
        k4_v, k4_q, k4_h = _deriv(v + dt * k3_v, q + dt * k3_q)

        v += (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
        q += (dt / 6.0) * (k1_q + 2.0 * k2_q + 2.0 * k3_q + k4_q)
        heat += (dt / 6.0) * (k1_h + 2.0 * k2_h + 2.0 * k3_h + k4_h)

        current, ke, cap_e, total_e = _metrics(v, q, heat)
        max_energy_error = max(max_energy_error, abs(total_e - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "velocity_mps": v,
                    "charge_c": q,
                    "current_a": current,
                    "kinetic_energy_j": ke,
                    "capacitor_energy_j": cap_e,
                    "joule_heat_j": heat,
                    "total_energy_j": total_e,
                }
            )

    current_f, ke_f, cap_f, total_f = _metrics(v, q, heat)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "velocity_mps": v,
        "charge_c": q,
        "current_a": current_f,
        "kinetic_energy_j": ke_f,
        "capacitor_energy_j": cap_f,
        "joule_heat_j": heat,
        "initial_energy_j": e0,
        "total_energy_j": total_f,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
