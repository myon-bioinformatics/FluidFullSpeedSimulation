"""Discrete-time Velocity Verlet simulation for photoelectron retarding-potential flight."""

import math
from typing import Any

HC_EV_NM = 1239.8419843320026
E_CHARGE_C = 1.602176634e-19
M_ELECTRON_KG = 9.1093837015e-31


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


def simulate_photoelectric_retarding_flight(
    duration_s: float = 2.0e-8,
    steps: int = 1000,
    *,
    wavelength_nm: float = 250.0,
    work_function_ev: float = 2.3,
    retarding_voltage_v: float = 1.5,
    plate_gap_m: float = 0.01,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Simulate fastest photoelectron flight under retarding potential via Velocity Verlet."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    wl = _validate_finite(wavelength_nm, "wavelength_nm", positive=True)
    phi = _validate_finite(work_function_ev, "work_function_ev", positive=True)
    v_ret = _validate_finite(retarding_voltage_v, "retarding_voltage_v", nonnegative=True)
    gap = _validate_finite(plate_gap_m, "plate_gap_m", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    k_max_ev = max(0.0, (HC_EV_NM / wl) - phi)
    e0 = k_max_ev * E_CHARGE_C
    x = 0.0
    v = math.sqrt((2.0 * e0) / M_ELECTRON_KG) if e0 > 0.0 else 0.0
    accel = -(E_CHARGE_C * v_ret) / (M_ELECTRON_KG * gap)
    dt = t_end / n_steps

    reached_anode = False
    max_x = x
    max_energy_error = 0.0

    def _energy(px: float, pv: float) -> float:
        return 0.5 * M_ELECTRON_KG * pv * pv + (E_CHARGE_C * v_ret * px) / gap

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "v_mps": v,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        if not reached_anode:
            x = x + v * dt + 0.5 * accel * dt * dt
            v = v + accel * dt
            if x >= gap:
                x = gap
                reached_anode = True
            elif x < 0.0:
                x = 0.0
                v = 0.0
            max_x = max(max_x, x)
            if x > 0.0 and not reached_anode:
                max_energy_error = max(max_energy_error, abs(_energy(x, v) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "v_mps": v,
                    "total_energy_j": _energy(x, v),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "emitted": e0 > 0.0,
        "reached_anode": reached_anode,
        "max_x_m": max_x,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
