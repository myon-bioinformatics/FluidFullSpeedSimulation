"""Discrete-time RK4 simulation for the Brusselator autocatalytic chemical oscillator."""

from typing import Any

from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_brusselator(
    duration_s: float = 30.0,
    steps: int = 3000,
    *,
    a_conc: float = 1.0,
    b_conc: float = 3.0,
    x0: float = 1.2,
    y0: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate Brusselator dX/dt = A - (B+1)X + X^2 Y, dY/dt = BX - X^2 Y via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    a = validate_finite(a_conc, "a_conc", positive=True)
    b = validate_finite(b_conc, "b_conc", nonnegative=True)
    x = validate_finite(x0, "x0", positive=True)
    y = validate_finite(y0, "y0", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    min_x = x
    max_x = x

    def _deriv(cx: float, cy: float) -> tuple[float, float]:
        x2y = cx * cx * cy
        return a - (b + 1.0) * cx + x2y, b * cx - x2y

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x": x, "y": y})

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, y)
        k2 = _deriv(x + 0.5 * dt * k1[0], y + 0.5 * dt * k1[1])
        k3 = _deriv(x + 0.5 * dt * k2[0], y + 0.5 * dt * k2[1])
        k4 = _deriv(x + dt * k3[0], y + dt * k3[1])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        min_x = min(min_x, x)
        max_x = max(max_x, x)

        if step in sample_idx:
            samples.append({"time_s": step * dt, "x": x, "y": y})

    return {
        "x": x,
        "y": y,
        "min_x": min_x,
        "max_x": max_x,
        "amplitude_x": max_x - min_x,
        "samples": samples,
    }
