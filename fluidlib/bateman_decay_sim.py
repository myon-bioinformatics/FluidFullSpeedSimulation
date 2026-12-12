"""Discrete-time RK4 simulation for Bateman two-step radioactive decay (A -> B -> C)."""

from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_bateman_decay(
    duration_s: float = 10.0,
    steps: int = 1000,
    *,
    lambda_a: float = 0.5,
    lambda_b: float = 0.2,
    n_a0: float = 1000.0,
    n_b0: float = 0.0,
    n_c0: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate two-step radioactive decay chain via RK4 with total-atom conservation."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    la = validate_finite(lambda_a, "lambda_a", positive=True)
    lb = validate_finite(lambda_b, "lambda_b", positive=True)
    n_a = validate_finite(n_a0, "n_a0", nonnegative=True)
    n_b = validate_finite(n_b0, "n_b0", nonnegative=True)
    n_c = validate_finite(n_c0, "n_c0", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    total0 = n_a + n_b + n_c
    max_n_b = n_b
    t_peak_b = 0.0
    max_err = 0.0

    def _deriv(a: float, b: float) -> tuple[float, float, float]:
        da = -la * a
        db = la * a - lb * b
        dc = lb * b
        return da, db, dc

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "n_a": n_a, "n_b": n_b, "n_c": n_c})

    for step in range(1, n_steps + 1):
        k1 = _deriv(n_a, n_b)
        k2 = _deriv(n_a + 0.5 * dt * k1[0], n_b + 0.5 * dt * k1[1])
        k3 = _deriv(n_a + 0.5 * dt * k2[0], n_b + 0.5 * dt * k2[1])
        k4 = _deriv(n_a + dt * k3[0], n_b + dt * k3[1])

        n_a += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        n_b += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        n_c += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        t_now = step * dt
        if n_b > max_n_b:
            max_n_b = n_b
            t_peak_b = t_now
        max_err = max(max_err, abs((n_a + n_b + n_c) - total0))

        if step in sample_idx:
            samples.append({"time_s": t_now, "n_a": n_a, "n_b": n_b, "n_c": n_c})

    return {
        "n_a": n_a,
        "n_b": n_b,
        "n_c": n_c,
        "max_n_b": max_n_b,
        "t_peak_b_s": t_peak_b,
        "max_conservation_error": max_err,
        "samples": samples,
    }
