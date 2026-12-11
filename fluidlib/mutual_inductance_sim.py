"""Discrete-time RK4 simulation for two mutually coupled symmetric LC circuits."""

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


def simulate_mutual_inductance_lc(
    duration_s: float = 4.0,
    steps: int = 2000,
    *,
    inductance_h: float = 1.0,
    mutual_m_h: float = 0.2,
    capacitance_f: float = 0.25,
    q1_0_c: float = 2.0,
    q2_0_c: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two mutually coupled LC loops via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    l = _validate_finite(inductance_h, "inductance_h", positive=True)
    m = _validate_finite(mutual_m_h, "mutual_m_h", nonnegative=True)
    if m >= l:
        raise ValueError("mutual_m_h must be < inductance_h")
    c = _validate_finite(capacitance_f, "capacitance_f", positive=True)
    q1 = _validate_finite(q1_0_c, "q1_0_c")
    q2 = _validate_finite(q2_0_c, "q2_0_c")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    i1 = 0.0
    i2 = 0.0
    denom = l * l - m * m

    def _deriv(sq1: float, sq2: float, si1: float, si2: float) -> tuple[float, float, float, float]:
        rhs1 = -sq1 / c
        rhs2 = -sq2 / c
        di1 = (l * rhs1 - m * rhs2) / denom
        di2 = (l * rhs2 - m * rhs1) / denom
        return si1, si2, di1, di2

    def _energy(sq1: float, sq2: float, si1: float, si2: float) -> float:
        cap_e = 0.5 * (sq1 * sq1 + sq2 * sq2) / c
        mag_e = 0.5 * l * (si1 * si1 + si2 * si2) + m * si1 * si2
        return cap_e + mag_e

    e0 = _energy(q1, q2, i1, i2)
    max_energy_error = 0.0

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "q1_c": q1,
                "q2_c": q2,
                "i1_a": i1,
                "i2_a": i2,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(q1, q2, i1, i2)
        k2 = _deriv(
            q1 + 0.5 * dt * k1[0],
            q2 + 0.5 * dt * k1[1],
            i1 + 0.5 * dt * k1[2],
            i2 + 0.5 * dt * k1[3],
        )
        k3 = _deriv(
            q1 + 0.5 * dt * k2[0],
            q2 + 0.5 * dt * k2[1],
            i1 + 0.5 * dt * k2[2],
            i2 + 0.5 * dt * k2[3],
        )
        k4 = _deriv(
            q1 + dt * k3[0],
            q2 + dt * k3[1],
            i1 + dt * k3[2],
            i2 + dt * k3[3],
        )

        q1 += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        q2 += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        i1 += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        i2 += (dt / 6.0) * (k1[3] + 2.0 * k2[3] + 2.0 * k3[3] + k4[3])

        energy = _energy(q1, q2, i1, i2)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "q1_c": q1,
                    "q2_c": q2,
                    "i1_a": i1,
                    "i2_a": i2,
                    "total_energy_j": energy,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "q1_c": q1,
        "q2_c": q2,
        "i1_a": i1,
        "i2_a": i2,
        "initial_energy_j": e0,
        "total_energy_j": _energy(q1, q2, i1, i2),
        "max_energy_error_j": max_energy_error,
        "samples": samples,
    }
