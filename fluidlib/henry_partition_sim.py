"""Discrete-time RK4 simulation for two-phase Henry's law gas-liquid mass transfer."""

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


def simulate_henry_partition(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    vol_gas_l: float = 2.0,
    vol_liq_l: float = 1.0,
    henry_h: float = 0.5,
    k_transfer_per_s: float = 0.4,
    c_gas_0: float = 1.0,
    c_liq_0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-phase gas-liquid mass transfer via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    vg = _validate_finite(vol_gas_l, "vol_gas_l", positive=True)
    vl = _validate_finite(vol_liq_l, "vol_liq_l", positive=True)
    h = _validate_finite(henry_h, "henry_h", positive=True)
    k = _validate_finite(k_transfer_per_s, "k_transfer_per_s", positive=True)
    cg = _validate_finite(c_gas_0, "c_gas_0", nonnegative=True)
    cl = _validate_finite(c_liq_0, "c_liq_0", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    m_tot = vg * cg + vl * cl
    dt = t_end / n_steps
    max_mass_error = 0.0

    def _deriv(scg: float, scl: float) -> tuple[float, float]:
        flux = k * (scg / h - scl)
        return -(vl / vg) * flux, flux

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "c_gas": cg, "c_liq": cl})

    for step in range(1, n_steps + 1):
        d1 = _deriv(cg, cl)
        d2 = _deriv(cg + 0.5 * dt * d1[0], cl + 0.5 * dt * d1[1])
        d3 = _deriv(cg + 0.5 * dt * d2[0], cl + 0.5 * dt * d2[1])
        d4 = _deriv(cg + dt * d3[0], cl + dt * d3[1])

        cg += (dt / 6.0) * (d1[0] + 2.0 * d2[0] + 2.0 * d3[0] + d4[0])
        cl += (dt / 6.0) * (d1[1] + 2.0 * d2[1] + 2.0 * d3[1] + d4[1])

        max_mass_error = max(max_mass_error, abs((vg * cg + vl * cl) - m_tot))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "c_gas": cg, "c_liq": cl})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "c_gas": cg,
        "c_liq": cl,
        "total_moles": m_tot,
        "max_mass_error": max_mass_error,
        "samples": samples,
    }
