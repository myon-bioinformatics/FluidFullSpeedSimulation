"""Discrete-time RK4 simulation for a two-stage RC ladder circuit."""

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


def simulate_two_stage_rc(
    duration_s: float = 0.01,
    steps: int = 2000,
    *,
    r1_ohm: float = 1000.0,
    c1_f: float = 1.0e-6,
    r2_ohm: float = 1000.0,
    c2_f: float = 1.0e-6,
    v_in: float = 5.0,
    v1_0: float = 0.0,
    v2_0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-stage RC ladder voltages and energy balance via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    r1 = _validate_finite(r1_ohm, "r1_ohm", positive=True)
    c1 = _validate_finite(c1_f, "c1_f", positive=True)
    r2 = _validate_finite(r2_ohm, "r2_ohm", positive=True)
    c2 = _validate_finite(c2_f, "c2_f", positive=True)
    vin = _validate_finite(v_in, "v_in")
    v1 = _validate_finite(v1_0, "v1_0")
    v2 = _validate_finite(v2_0, "v2_0")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    heat = 0.0
    w_in = 0.0
    e0 = 0.5 * c1 * v1 * v1 + 0.5 * c2 * v2 * v2
    max_energy_error = 0.0

    def _deriv(sv1: float, sv2: float) -> tuple[float, float, float, float]:
        i1 = (vin - sv1) / r1
        i2 = (sv1 - sv2) / r2
        dv1 = (i1 - i2) / c1
        dv2 = i2 / c2
        p_heat = i1 * i1 * r1 + i2 * i2 * r2
        p_in = vin * i1
        return dv1, dv2, p_heat, p_in

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "v1_v": v1,
                "v2_v": v2,
                "joule_heat_j": heat,
                "input_work_j": w_in,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(v1, v2)
        k2 = _deriv(v1 + 0.5 * dt * k1[0], v2 + 0.5 * dt * k1[1])
        k3 = _deriv(v1 + 0.5 * dt * k2[0], v2 + 0.5 * dt * k2[1])
        k4 = _deriv(v1 + dt * k3[0], v2 + dt * k3[1])

        v1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        heat += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        w_in += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        cap_e = 0.5 * c1 * v1 * v1 + 0.5 * c2 * v2 * v2
        max_energy_error = max(max_energy_error, abs((cap_e + heat - w_in) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "v1_v": v1,
                    "v2_v": v2,
                    "joule_heat_j": heat,
                    "input_work_j": w_in,
                }
            )

    cap_f = 0.5 * c1 * v1 * v1 + 0.5 * c2 * v2 * v2
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "v1_v": v1,
        "v2_v": v2,
        "capacitor_energy_j": cap_f,
        "joule_heat_j": heat,
        "input_work_j": w_in,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
