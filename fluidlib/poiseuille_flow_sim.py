"""Discrete concentric-shell radial integration for Hagen-Poiseuille pipe flow."""

import math
from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def simulate_poiseuille_radial_profile(
    num_shells: int = 80,
    *,
    radius_m: float = 0.005,
    length_m: float = 1.0,
    viscosity_pa_s: float = 0.0035,
    pressure_drop_pa: float = 1000.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate concentric-shell laminar velocity profile v(r) and total flow rate Q."""
    n_shells = validate_positive_int(num_shells, "num_shells")
    r_max = validate_finite(radius_m, "radius_m", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    eta = validate_finite(viscosity_pa_s, "viscosity_pa_s", positive=True)
    dp = validate_finite(pressure_drop_pa, "pressure_drop_pa", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    dr = r_max / n_shells
    coeff = dp / (4.0 * eta * length)
    q_total = 0.0
    sample_idx = sample_indices(n_shells - 1, n_samples)
    samples: list[dict[str, float]] = []

    for i in range(n_shells):
        r_mid = (i + 0.5) * dr
        v_r = coeff * (r_max * r_max - r_mid * r_mid)
        dq = 2.0 * math.pi * r_mid * dr * v_r
        q_total += dq
        if i in sample_idx:
            samples.append({"radius_m": r_mid, "velocity_mps": v_r, "shell_flow_m3_s": dq})

    q_exact = (math.pi * (r_max**4) * dp) / (8.0 * eta * length)
    return {
        "num_shells": n_shells,
        "flow_rate_m3_s": q_total,
        "exact_flow_rate_m3_s": q_exact,
        "flow_error_m3_s": abs(q_total - q_exact),
        "v_center_mps": coeff * r_max * r_max,
        "samples": numbered_observations(samples),
    }
