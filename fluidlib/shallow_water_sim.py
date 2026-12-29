"""Discrete 1D FDTD leapfrog simulation for linear shallow-water wave propagation."""

import math
from typing import Any

from fluidlib.exam_science_common import STANDARD_GRAVITY_MPS2
from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_shallow_water_1d(
    duration_s: float = 10.0,
    steps: int = 500,
    *,
    num_nodes: int = 81,
    length_m: float = 4000.0,
    depth_m: float = 40.0,
    gravity_mps2: float = STANDARD_GRAVITY_MPS2,
    amplitude_m: float = 0.5,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate 1D linear shallow-water equations with staggered leapfrog FDTD."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_nodes = validate_positive_int(num_nodes, "num_nodes")
    length = validate_finite(length_m, "length_m", positive=True)
    h = validate_finite(depth_m, "depth_m", positive=True)
    g = validate_finite(gravity_mps2, "gravity_mps2", positive=True)
    amp = validate_finite(amplitude_m, "amplitude_m", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")

    dx = length / (n_nodes - 1)
    dt = t_end / n_steps
    c = math.sqrt(g * h)
    courant = c * dt / dx
    if courant > 1.0:
        raise ValueError(f"CFL stability violated: courant={courant:.4f} > 1.0")

    sigma = 0.1 * length
    x0 = 0.5 * length
    eta = [amp * math.exp(-0.5 * ((i * dx - x0) / sigma) ** 2) for i in range(n_nodes)]
    u = [0.0] * (n_nodes - 1)

    def _energy(eta_arr: list[float], u_arr: list[float]) -> float:
        e_pot = 0.5 * g * sum(val * val for val in eta_arr) * dx
        e_kin = 0.5 * h * sum(val * val for val in u_arr) * dx
        return e_pot + e_kin

    e0 = _energy(eta, u)
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "center_eta_m": eta[n_nodes // 2], "energy": e0})

    for step in range(1, n_steps + 1):
        for i in range(n_nodes - 1):
            u[i] -= g * (dt / dx) * (eta[i + 1] - eta[i])
        # Reflective boundary fluxes at i=0 and i=n_nodes-1 (u_wall = 0)
        eta[0] -= h * (dt / dx) * (u[0] - 0.0)
        for i in range(1, n_nodes - 1):
            eta[i] -= h * (dt / dx) * (u[i] - u[i - 1])
        eta[n_nodes - 1] -= h * (dt / dx) * (0.0 - u[n_nodes - 2])

        e_now = _energy(eta, u)
        max_err = max(max_err, abs(e_now - e0))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "center_eta_m": eta[n_nodes // 2], "energy": e_now})

    return {
        "courant": courant,
        "center_eta_m": eta[n_nodes // 2],
        "initial_energy": e0,
        "final_energy": _energy(eta, u),
        "max_energy_error": max_err,
        "samples": numbered_observations(samples),
    }
