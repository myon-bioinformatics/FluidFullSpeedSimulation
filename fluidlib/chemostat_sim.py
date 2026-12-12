"""Discrete-time RK4 simulation for a Monod chemostat bioreactor."""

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


def simulate_chemostat(
    duration_s: float = 20.0,
    steps: int = 2000,
    *,
    dilution_rate: float = 0.3,
    s_in: float = 2.0,
    mu_max: float = 0.8,
    k_s: float = 0.4,
    yield_y: float = 0.5,
    s0: float = 1.5,
    x0: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Monod chemostat dynamics (S, X) via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    d = _validate_finite(dilution_rate, "dilution_rate", positive=True)
    sin = _validate_finite(s_in, "s_in", positive=True)
    mumax = _validate_finite(mu_max, "mu_max", positive=True)
    ks = _validate_finite(k_s, "k_s", positive=True)
    y = _validate_finite(yield_y, "yield_y", positive=True)
    s = _validate_finite(s0, "s0", nonnegative=True)
    x = _validate_finite(x0, "x0", nonnegative=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(ss: float, sx: float) -> tuple[float, float]:
        mu = mumax * ss / (ks + ss) if ss > 0.0 else 0.0
        ds = d * (sin - ss) - (mu * sx) / y
        dx = (mu - d) * sx
        return ds, dx

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "substrate": s, "biomass": x})

    for step in range(1, n_steps + 1):
        k1 = _deriv(s, x)
        k2 = _deriv(s + 0.5 * dt * k1[0], x + 0.5 * dt * k1[1])
        k3 = _deriv(s + 0.5 * dt * k2[0], x + 0.5 * dt * k2[1])
        k4 = _deriv(s + dt * k3[0], x + dt * k3[1])

        s += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        x += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            samples.append({"time_s": step * dt, "substrate": s, "biomass": x})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "substrate": s,
        "biomass": x,
        "samples": samples,
    }
