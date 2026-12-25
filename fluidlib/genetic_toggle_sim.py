"""Discrete-time RK4 simulation for a bistable genetic toggle switch."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_genetic_toggle(
    duration_s: float = 15.0,
    steps: int = 1500,
    *,
    alpha: float = 4.0,
    hill_n: float = 2.0,
    u0: float = 2.5,
    v0: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate mutual-repression genetic toggle switch via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a = validate_finite(alpha, "alpha", positive=True)
    n = validate_finite(hill_n, "hill_n", positive=True)
    u = validate_finite(u0, "u0", nonnegative=True)
    v = validate_finite(v0, "v0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps

    def _deriv(su: float, sv: float) -> tuple[float, float]:
        du = a / (1.0 + (max(sv, 0.0) ** n)) - su
        dv = a / (1.0 + (max(su, 0.0) ** n)) - sv
        return du, dv

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "u": u, "v": v})

    for step in range(1, n_steps + 1):
        k1 = _deriv(u, v)
        k2 = _deriv(u + 0.5 * dt * k1[0], v + 0.5 * dt * k1[1])
        k3 = _deriv(u + 0.5 * dt * k2[0], v + 0.5 * dt * k2[1])
        k4 = _deriv(u + dt * k3[0], v + dt * k3[1])

        u += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        v += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        if step in sample_idx:
            samples.append({"time_s": step * dt, "u": u, "v": v})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "u": u,
        "v": v,
        "samples": numbered_observations(samples),
    }
