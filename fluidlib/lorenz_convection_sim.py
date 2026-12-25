"""Discrete-time RK4 simulation for Lorenz atmospheric convection."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_lorenz_convection(
    duration_s: float = 10.0,
    steps: int = 2000,
    *,
    sigma: float = 10.0,
    rho: float = 28.0,
    beta: float = 8.0 / 3.0,
    x0: float = 1.0,
    y0: float = 1.0,
    z0: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate the 3D Lorenz chaotic convection system via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    sig = validate_finite(sigma, "sigma", positive=True)
    r = validate_finite(rho, "rho", positive=True)
    b = validate_finite(beta, "beta", positive=True)
    x = validate_finite(x0, "x0")
    y = validate_finite(y0, "y0")
    z = validate_finite(z0, "z0")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    max_z = z

    def _deriv(sx: float, sy: float, sz: float) -> tuple[float, float, float]:
        return sig * (sy - sx), sx * (r - sz) - sy, sx * sy - b * sz

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x": x, "y": y, "z": z})

    for step in range(1, n_steps + 1):
        k1 = _deriv(x, y, z)
        k2 = _deriv(x + 0.5 * dt * k1[0], y + 0.5 * dt * k1[1], z + 0.5 * dt * k1[2])
        k3 = _deriv(x + 0.5 * dt * k2[0], y + 0.5 * dt * k2[1], z + 0.5 * dt * k2[2])
        k4 = _deriv(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2])

        x += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        y += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        z += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])
        max_z = max(max_z, z)

        if step in sample_idx:
            samples.append({"time_s": step * dt, "x": x, "y": y, "z": z})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "x": x,
        "y": y,
        "z": z,
        "max_z": max_z,
        "samples": numbered_observations(samples),
    }
