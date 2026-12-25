"""Discrete-altitude RK4 integration for hydrostatic atmospheric pressure and column mass."""

from typing import Any

from . import R_GAS


from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_atmospheric_profile(
    max_altitude_m: float = 10000.0,
    steps: int = 1000,
    *,
    p0_pa: float = 101325.0,
    t0_k: float = 288.15,
    lapse_rate_k_per_m: float = 0.0065,
    molar_mass_kg_per_mol: float = 0.0289644,
    g_mps2: float = 9.80665,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate dP/dz = -rho * g and column mass dSigma/dz = rho via RK4."""
    z_end = validate_finite(max_altitude_m, "max_altitude_m", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    p0 = validate_finite(p0_pa, "p0_pa", positive=True)
    t0 = validate_finite(t0_k, "t0_k", positive=True)
    gamma = validate_finite(lapse_rate_k_per_m, "lapse_rate_k_per_m", nonnegative=True)
    m_mol = validate_finite(molar_mass_kg_per_mol, "molar_mass_kg_per_mol", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    if t0 - gamma * z_end <= 0.0:
        raise ValueError("max_altitude_m exceeds top of linear-lapse atmosphere (temperature <= 0 K)")

    dz = z_end / n_steps
    p = p0
    col_mass = 0.0
    max_hydrostatic_error = 0.0

    def _rho(alt: float, press: float) -> float:
        temp = t0 - gamma * alt
        return (press * m_mol) / (R_GAS * temp)

    def _deriv(alt: float, press: float) -> tuple[float, float]:
        rho = _rho(alt, press)
        return -rho * g, rho

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "altitude_m": 0.0,
                "temperature_k": t0,
                "pressure_pa": p,
                "density_kg_per_m3": _rho(0.0, p),
                "column_mass_kg_per_m2": col_mass,
            }
        )

    for step in range(1, n_steps + 1):
        z = (step - 1) * dz
        k1 = _deriv(z, p)
        k2 = _deriv(z + 0.5 * dz, p + 0.5 * dz * k1[0])
        k3 = _deriv(z + 0.5 * dz, p + 0.5 * dz * k2[0])
        k4 = _deriv(z + dz, p + dz * k3[0])

        p += (dz / 6.0) * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0])
        col_mass += (dz / 6.0) * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])

        z_next = step * dz
        max_hydrostatic_error = max(max_hydrostatic_error, abs((p0 - p) - g * col_mass))
        if step in sample_idx:
            samples.append(
                {
                    "altitude_m": z_next,
                    "temperature_k": t0 - gamma * z_next,
                    "pressure_pa": p,
                    "density_kg_per_m3": _rho(z_next, p),
                    "column_mass_kg_per_m2": col_mass,
                }
            )

    return {
        "max_altitude_m": z_end,
        "steps": n_steps,
        "temperature_k": t0 - gamma * z_end,
        "pressure_pa": p,
        "density_kg_per_m3": _rho(z_end, p),
        "column_mass_kg_per_m2": col_mass,
        "max_hydrostatic_error_pa": max_hydrostatic_error,
        "samples": numbered_observations(samples),
    }
