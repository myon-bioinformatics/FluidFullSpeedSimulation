"""Discrete-time Velocity Verlet simulation for adiabatic magnetic-mirror trapping."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_magnetic_mirror(
    duration_s: float = 3.0e-5,
    steps: int = 2000,
    *,
    mass_kg: float = 1.0e-26,
    b0_tesla: float = 1.0,
    gradient_alpha_per_m2: float = 4.0,
    pitch_angle_deg: float = 30.0,
    energy_j: float = 1.0e-15,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate axial guiding-center motion m * z'' = -mu * dB/dz via Velocity Verlet."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    m = validate_finite(mass_kg, "mass_kg", positive=True)
    b0 = validate_finite(b0_tesla, "b0_tesla", positive=True)
    alpha = validate_finite(gradient_alpha_per_m2, "gradient_alpha_per_m2", positive=True)
    pitch = validate_finite(pitch_angle_deg, "pitch_angle_deg", positive=True)
    if pitch >= 90.0:
        raise ValueError("pitch_angle_deg must be in (0, 90)")
    e_tot = validate_finite(energy_j, "energy_j", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    sin_th = math.sin(math.radians(pitch))
    cos_th = math.cos(math.radians(pitch))
    mu = (e_tot * sin_th * sin_th) / b0
    vz = math.sqrt((2.0 * e_tot * cos_th * cos_th) / m)
    z = 0.0
    dt = t_end / n_steps

    k_spring = 2.0 * mu * b0 * alpha

    def _accel(pz: float) -> float:
        return -(k_spring * pz) / m

    def _energy(pz: float, pvz: float) -> float:
        b_z = b0 * (1.0 + alpha * pz * pz)
        return 0.5 * m * pvz * pvz + mu * b_z

    e0 = _energy(z, vz)
    max_z = abs(z)
    max_energy_error = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "z_m": z, "vz_mps": vz, "total_energy_j": e0})

    acc = _accel(z)
    for step in range(1, n_steps + 1):
        z = z + vz * dt + 0.5 * acc * dt * dt
        acc_new = _accel(z)
        vz = vz + 0.5 * (acc + acc_new) * dt
        acc = acc_new

        max_z = max(max_z, abs(z))
        energy = _energy(z, vz)
        max_energy_error = max(max_energy_error, abs(energy - e0))

        if step in sample_idx:
            samples.append({"time_s": step * dt, "z_m": z, "vz_mps": vz, "total_energy_j": energy})

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "z_m": z,
        "vz_mps": vz,
        "max_z_m": max_z,
        "initial_energy_j": e0,
        "total_energy_j": _energy(z, vz),
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
