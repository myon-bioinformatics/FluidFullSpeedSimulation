"""Discrete-time RK4 simulation for Nernst concentration cell discharge."""

import math
from typing import Any

R_GAS = 8.314462618
FARADAY = 96485.33212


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


def simulate_nernst_cell_discharge(
    duration_s: float = 100.0,
    steps: int = 1000,
    *,
    c_anode_m: float = 0.01,
    c_cathode_m: float = 1.0,
    valence_z: int = 2,
    temp_k: float = 298.15,
    vol_l: float = 1.0,
    load_ohm: float = 10.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate concentration cell discharge across a resistive load via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    ca = _validate_finite(c_anode_m, "c_anode_m", positive=True)
    cc = _validate_finite(c_cathode_m, "c_cathode_m", positive=True)
    z = _validate_positive_int(valence_z, "valence_z")
    temp = _validate_finite(temp_k, "temp_k", positive=True)
    vol = _validate_finite(vol_l, "vol_l", positive=True)
    r_load = _validate_finite(load_ohm, "load_ohm", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    total_c = ca + cc
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _voltage(sca: float, scc: float) -> float:
        return ((R_GAS * temp) / (z * FARADAY)) * math.log(scc / sca)

    def _deriv(sca: float, scc: float) -> tuple[float, float]:
        current = _voltage(sca, scc) / r_load
        dc = current / (z * FARADAY * vol)
        return dc, -dc

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "c_anode_m": ca,
                "c_cathode_m": cc,
                "e_cell_v": _voltage(ca, cc),
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(ca, cc)
        k2 = _deriv(ca + 0.5 * dt * k1[0], cc + 0.5 * dt * k1[1])
        k3 = _deriv(ca + 0.5 * dt * k2[0], cc + 0.5 * dt * k2[1])
        k4 = _deriv(ca + dt * k3[0], cc + dt * k3[1])

        ca += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        cc += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        max_mass_error = max(max_mass_error, abs((ca + cc) - total_c))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "c_anode_m": ca,
                    "c_cathode_m": cc,
                    "e_cell_v": _voltage(ca, cc),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_anode_m": ca,
        "c_cathode_m": cc,
        "e_cell_v": _voltage(ca, cc),
        "max_mass_error_m": max_mass_error,
        "samples": samples,
    }
