"""Discrete-time RK4 simulation for the Van der Pol self-sustained oscillator."""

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


def simulate_van_der_pol(
    duration_s: float = 20.0,
    steps: int = 4000,
    *,
    mu: float = 1.0,
    x0: float = 0.2,
    v0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate x'' - mu * (1 - x^2) * x' + x = 0 via RK4."""
    t_end = _validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = _validate_positive_int(steps, "steps")
    mu_val = _validate_finite(mu, "mu", positive=True)
    x = _validate_finite(x0, "x0")
    v = _validate_finite(v0, "v0")
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    w_nc = 0.0
    e0 = 0.5 * (x * x + v * v)
    max_energy_error = 0.0
    max_abs_x = abs(x)

    def _deriv(sx: float, sv: float) -> tuple[float, float, float]:
        acc = mu_val * (1.0 - sx * sx) * sv - sx
        dw = mu_val * (1.0 - sx * sx) * sv * sv
        return sv, acc, dw

    sample_idx = _sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x": x,
                "v": v,
                "energy": e0,
                "nonconservative_work": w_nc,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, v)
        k2 = _deriv(x + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1])
        k3 = _deriv(x + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1])
        k4 = _deriv(x + dt * k3[0], v + dt * k3[1])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w_nc += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        max_abs_x = max(max_abs_x, abs(x))
        energy = 0.5 * (x * x + v * v)
        max_energy_error = max(max_energy_error, abs((energy - w_nc) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x": x,
                    "v": v,
                    "energy": energy,
                    "nonconservative_work": w_nc,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x": x,
        "v": v,
        "max_amplitude": max_abs_x,
        "initial_energy": e0,
        "energy": 0.5 * (x * x + v * v),
        "nonconservative_work": w_nc,
        "max_energy_error": max_energy_error,
        "samples": samples,
    }
