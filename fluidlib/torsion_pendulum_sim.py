"""Discrete-time RK4 simulation for a damped rotational torsion pendulum."""

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_torsion_pendulum(
    duration_s: float = 5.0,
    steps: int = 2000,
    *,
    inertia_kg_m2: float = 0.05,
    torsion_k_nm_per_rad: float = 0.2,
    damping_c: float = 0.02,
    theta0_rad: float = 0.5,
    omega0_rad_s: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate I * theta'' + c * theta' + kappa * theta = 0 via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    i_rot = validate_finite(inertia_kg_m2, "inertia_kg_m2", positive=True)
    kappa = validate_finite(torsion_k_nm_per_rad, "torsion_k_nm_per_rad", positive=True)
    c = validate_finite(damping_c, "damping_c", nonnegative=True)
    theta = validate_finite(theta0_rad, "theta0_rad")
    omega = validate_finite(omega0_rad_s, "omega0_rad_s")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dt = t_end / n_steps
    w_damp = 0.0
    e0 = 0.5 * i_rot * omega * omega + 0.5 * kappa * theta * theta
    max_energy_error = 0.0

    def _deriv(sth: float, som: float) -> tuple[float, float, float]:
        alpha = (-c * som - kappa * sth) / i_rot
        return som, alpha, c * som * som

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "theta_rad": theta,
                "omega_rad_s": omega,
                "dissipated_energy_j": w_damp,
                "total_energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        k1 = _deriv(theta, omega)
        k2 = _deriv(theta + 0.5 * dt * k1[0], omega + 0.5 * dt * k1[1])
        k3 = _deriv(theta + 0.5 * dt * k2[0], omega + 0.5 * dt * k2[1])
        k4 = _deriv(theta + dt * k3[0], omega + dt * k3[1])

        theta += (dt / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        omega += (dt / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])
        w_damp += (dt / 6.0) * (k1[2] + 2.0 * k2[2] + 2.0 * k3[2] + k4[2])

        mech_e = 0.5 * i_rot * omega * omega + 0.5 * kappa * theta * theta
        max_energy_error = max(max_energy_error, abs((mech_e + w_damp) - e0))

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "theta_rad": theta,
                    "omega_rad_s": omega,
                    "dissipated_energy_j": w_damp,
                    "total_energy_j": mech_e,
                }
            )

    mech_f = 0.5 * i_rot * omega * omega + 0.5 * kappa * theta * theta
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "theta_rad": theta,
        "omega_rad_s": omega,
        "mechanical_energy_j": mech_f,
        "dissipated_energy_j": w_damp,
        "initial_energy_j": e0,
        "max_energy_error_j": max_energy_error,
        "samples": numbered_observations(samples),
    }
