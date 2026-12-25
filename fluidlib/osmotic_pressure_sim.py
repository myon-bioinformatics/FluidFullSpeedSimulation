"""Discrete-time RK4 simulation for osmotic column rise toward van 't Hoff equilibrium."""

from typing import Any

from . import R_GAS
from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int



def simulate_osmotic_rise(
    duration_s: float = 50.0,
    steps: int = 1000,
    *,
    molarity_mol_per_l: float = 0.1,
    vant_hoff_i: float = 2.0,
    temp_k: float = 298.15,
    density_kg_m3: float = 1000.0,
    g_mps2: float = 9.8,
    hydraulic_k: float = 1.0e-5,
    initial_height_m: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dh/dt = k_hyd * (Pi - rho * g * h) via RK4."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    mol_l = validate_finite(molarity_mol_per_l, "molarity_mol_per_l", nonnegative=True)
    i_factor = validate_finite(vant_hoff_i, "vant_hoff_i", positive=True)
    temp = validate_finite(temp_k, "temp_k", positive=True)
    rho = validate_finite(density_kg_m3, "density_kg_m3", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    k_hyd = validate_finite(hydraulic_k, "hydraulic_k", positive=True)
    h = validate_finite(initial_height_m, "initial_height_m", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    pi_pa = i_factor * (mol_l * 1000.0) * R_GAS * temp
    dt = t_end / n_steps

    def _dhdt(sh: float) -> float:
        return k_hyd * (pi_pa - rho * g * sh)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "height_m": h, "net_pressure_pa": pi_pa - rho * g * h})

    for step in range(1, n_steps + 1):
        k1 = _dhdt(h)
        k2 = _dhdt(h + 0.5 * dt * k1)
        k3 = _dhdt(h + 0.5 * dt * k2)
        k4 = _dhdt(h + dt * k3)
        h += (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)

        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "height_m": h,
                    "net_pressure_pa": pi_pa - rho * g * h,
                }
            )

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "height_m": h,
        "osmotic_pressure_pa": pi_pa,
        "net_pressure_pa": pi_pa - rho * g * h,
        "samples": numbered_observations(samples),
    }
