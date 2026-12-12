"""Discrete-time RK4 simulation for vertical rocket ascent with variable mass."""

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


def simulate_rocket_ascent(
    duration_s: float = 40.0,
    steps: int = 2000,
    *,
    initial_mass_kg: float = 1000.0,
    dry_mass_kg: float = 200.0,
    exhaust_vel_mps: float = 2500.0,
    burn_rate_kg_s: float = 20.0,
    g_mps2: float = 9.8,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate vertical variable-mass rocket ascent and coasting via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    m0 = _validate_finite(initial_mass_kg, "initial_mass_kg", positive=True)
    md = _validate_finite(dry_mass_kg, "dry_mass_kg", positive=True)
    if md >= m0:
        raise ValueError("dry_mass_kg must be < initial_mass_kg")
    vex = _validate_finite(exhaust_vel_mps, "exhaust_vel_mps", positive=True)
    mdot = _validate_finite(burn_rate_kg_s, "burn_rate_kg_s", positive=True)
    g = _validate_finite(g_mps2, "g_mps2", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    t_burn = (m0 - md) / mdot
    dt = t_end / n_steps
    h = 0.0
    v = 0.0

    def _mass(time: float) -> float:
        return max(md, m0 - mdot * time)

    def _deriv(time: float, vel: float) -> tuple[float, float]:
        if time < t_burn:
            m_cur = _mass(time)
            acc = (mdot * vex) / m_cur - g
        else:
            acc = -g
        return vel, acc

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "altitude_m": h, "velocity_mps": v, "mass_kg": m0})

    for step in range(1, n_steps + 1):
        t = (step - 1) * dt
        k1 = _deriv(t, v)
        k2 = _deriv(t + 0.5 * dt, v + 0.5 * dt * k1[1])
        k3 = _deriv(t + 0.5 * dt, v + 0.5 * dt * k2[1])
        k4 = _deriv(t + dt, v + dt * k3[1])

        h += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            t_cur = step * dt
            samples.append(
                {
                    "time_s": t_cur,
                    "altitude_m": h,
                    "velocity_mps": v,
                    "mass_kg": _mass(t_cur),
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "altitude_m": h,
        "velocity_mps": v,
        "mass_kg": _mass(t_end),
        "samples": samples,
    }
