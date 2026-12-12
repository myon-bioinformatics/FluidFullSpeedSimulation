"""Discrete-time RK4 simulation for Semenov Arrhenius thermal runaway."""

import math
from typing import Any

R_GAS = 8.314462618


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


def simulate_thermal_runaway(
    duration_s: float = 100.0,
    steps: int = 2000,
    *,
    c_v_j_per_k: float = 500.0,
    heat_gen_prefactor_w: float = 1.0e14,
    activation_energy_j_per_mol: float = 80000.0,
    ua_w_per_k: float = 5.0,
    t_ambient_k: float = 350.0,
    t0_k: float = 355.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Semenov exothermic reaction with Arrhenius heat generation & Newton cooling."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    c_v = _validate_finite(c_v_j_per_k, "c_v_j_per_k", positive=True)
    q_pre = _validate_finite(heat_gen_prefactor_w, "heat_gen_prefactor_w", nonnegative=True)
    ea = _validate_finite(activation_energy_j_per_mol, "activation_energy_j_per_mol", positive=True)
    ua = _validate_finite(ua_w_per_k, "ua_w_per_k", nonnegative=True)
    ta = _validate_finite(t_ambient_k, "t_ambient_k", positive=True)
    temp = _validate_finite(t0_k, "t0_k", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    q_gen = 0.0
    q_rem = 0.0
    e0 = c_v * temp
    max_temp = temp
    max_energy_error = 0.0

    def _deriv(st: float) -> tuple[float, float, float]:
        gen = q_pre * math.exp(-ea / (R_GAS * max(st, 1.0)))
        rem = ua * (st - ta)
        return (gen - rem) / c_v, gen, rem

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "temperature_k": temp,
                "heat_generated_j": q_gen,
                "heat_removed_j": q_rem,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(temp)
        k2 = _deriv(temp + 0.5 * dt * k1[0])
        k3 = _deriv(temp + 0.5 * dt * k2[0])
        k4 = _deriv(temp + dt * k3[0])

        temp += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        q_gen += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        q_rem += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        max_temp = max(max_temp, temp)
        bal = c_v * temp - q_gen + q_rem
        max_energy_error = max(max_energy_error, abs(bal - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "temperature_k": temp,
                    "heat_generated_j": q_gen,
                    "heat_removed_j": q_rem,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "temperature_k": temp,
        "max_temperature_k": max_temp,
        "heat_generated_j": q_gen,
        "heat_removed_j": q_rem,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
