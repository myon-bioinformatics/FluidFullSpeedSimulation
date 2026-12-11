"""Discrete-time RK4 simulation for an RLC series circuit."""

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


def simulate_rlc_circuit(
    duration_s: float = 2.0,
    steps: int = 2000,
    *,
    resistance_ohm: float = 4.0,
    inductance_h: float = 1.0,
    capacitance_f: float = 0.25,
    q0_c: float = 2.0,
    i0_a: float = 0.0,
    emf_v: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate RLC series circuit dynamics and energy balance via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    r = _validate_finite(resistance_ohm, "resistance_ohm", nonnegative=True)
    l = _validate_finite(inductance_h, "inductance_h", positive=True)
    c = _validate_finite(capacitance_f, "capacitance_f", positive=True)
    q = _validate_finite(q0_c, "q0_c")
    i = _validate_finite(i0_a, "i0_a")
    emf = _validate_finite(emf_v, "emf_v")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    heat = 0.0
    emf_work = 0.0
    e0 = 0.5 * q * q / c + 0.5 * l * i * i
    max_energy_error = 0.0

    def _deriv(charge: float, curr: float) -> tuple[float, float, float, float]:
        di = (emf - r * curr - charge / c) / l
        return curr, di, r * curr * curr, emf * curr

    def _metrics(charge: float, curr: float, h: float, w_emf: float) -> tuple[float, float, float]:
        cap_e = 0.5 * charge * charge / c
        ind_e = 0.5 * l * curr * curr
        bal = cap_e + ind_e + h - w_emf
        return cap_e, ind_e, bal

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        ce0, ie0, bal0 = _metrics(q, i, heat, emf_work)
        samples.append(
            {
                "time_s": 0.0,
                "charge_c": q,
                "current_a": i,
                "capacitor_energy_j": ce0,
                "inductor_energy_j": ie0,
                "dissipated_energy_j": heat,
                "emf_work_j": emf_work,
                "energy_balance_j": bal0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(q, i)
        k2 = _deriv(q + 0.5 * dt * k1[0], i + 0.5 * dt * k1[1])
        k3 = _deriv(q + 0.5 * dt * k2[0], i + 0.5 * dt * k2[1])
        k4 = _deriv(q + dt * k3[0], i + dt * k3[1])

        q += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        i += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        heat += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        emf_work += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        ce, ie, bal = _metrics(q, i, heat, emf_work)
        max_energy_error = max(max_energy_error, abs(bal - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "charge_c": q,
                    "current_a": i,
                    "capacitor_energy_j": ce,
                    "inductor_energy_j": ie,
                    "dissipated_energy_j": heat,
                    "emf_work_j": emf_work,
                    "energy_balance_j": bal,
                }
            )

    ce_f, ie_f, bal_f = _metrics(q, i, heat, emf_work)
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "charge_c": q,
        "current_a": i,
        "capacitor_energy_j": ce_f,
        "inductor_energy_j": ie_f,
        "dissipated_energy_j": heat,
        "emf_work_j": emf_work,
        "initial_energy_j": e0,
        "energy_balance_j": bal_f,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
