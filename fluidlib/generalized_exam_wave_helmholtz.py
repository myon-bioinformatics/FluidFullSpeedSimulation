"""Generalized exam-science wave: helmholtz_axial_field_profile and 5 more systems.

One module per wave, auto-discovered by ``generalized_exam_suite`` via the
``generalized_exam_wave_`` prefix; adding a wave must not edit the suite,
the catalog, or the shared catalog test. ``EXAM_SIMS`` maps system_id to
the simulation function; duplicate system_ids fail at import time.
"""

import math
from typing import Any

from fluidlib.exam_science_common import EARTH_OMEGA_RAD_S, STANDARD_GRAVITY_MPS2
from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _sim_helmholtz_axial_field(duration_s: float = 0.1, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    z_half = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r = validate_finite(params.get("coil_radius_m", 0.1), "coil_radius_m", positive=True)
    d = validate_finite(params.get("separation_m", 0.1), "separation_m", positive=True)
    n_turns = validate_positive_int(params.get("turns_n", 100), "turns_n")
    i_cur = validate_finite(params.get("current_a", 2.0), "current_a", nonnegative=True)
    prefactor = 0.5 * (4.0e-7 * math.pi) * n_turns * i_cur * r * r

    def b_at(z_val: float) -> float:
        return prefactor * (
            ((r * r + (z_val - 0.5 * d) ** 2) ** -1.5)
            + ((r * r + (z_val + 0.5 * d) ** 2) ** -1.5)
        )

    b0 = b_at(0.0)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_dev = 0.0
    last_b = b0
    for step in range(n_steps + 1):
        z = -z_half + (2.0 * z_half * step) / n_steps
        b_z = b_at(z)
        last_b = b_z
        if b0 > 0.0:
            max_dev = max(max_dev, abs(b_z - b0) / b0)
        if step in sample_idx:
            samples.append({"axial_z_m": z, "magnetic_field_t": b_z})

    return {
        "center_field_t": b0,
        "edge_field_t": last_b,
        "max_relative_deviation": max_dev,
        "samples": samples,
    }


def _sim_coriolis_deflection(duration_s: float | None = None, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    lat = validate_finite(params.get("latitude_deg", 35.6762), "latitude_deg")
    if abs(lat) > 90.0:
        raise ValueError("latitude_deg must be in [-90, 90]")
    h = validate_finite(params.get("drop_height_m", 100.0), "drop_height_m", nonnegative=True)
    omega = validate_finite(params.get("earth_omega_rad_s", EARTH_OMEGA_RAD_S), "earth_omega_rad_s", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    t_fall = math.sqrt((2.0 * h) / g) if duration_s is None else duration_s
    lat_rad = math.radians(lat)
    omega_y = omega * math.cos(lat_rad)
    omega_z = omega * math.sin(lat_rad)

    return run_generalized_rk4(
        duration_s=t_fall,
        steps=steps,
        initial_state=(0.0, 0.0, h, 0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            y[3],
            y[4],
            y[5],
            2.0 * (y[4] * omega_z - y[5] * omega_y),
            -2.0 * y[3] * omega_z,
            -g + 2.0 * y[3] * omega_y,
        ),
        state_names=("east_x_m", "north_y_m", "altitude_z_m", "vx_mps", "vy_mps", "vz_mps"),
        invariant_fn=lambda _t, y: 0.5 * (y[3] * y[3] + y[4] * y[4] + y[5] * y[5]) + g * y[2],
        sample_count=sample_count,
    )


def _sim_autocatalytic_reaction(duration_s: float = 10.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    a0 = validate_finite(params.get("a0_m", 0.99), "a0_m", nonnegative=True)
    b0 = validate_finite(params.get("b0_m", 0.01), "b0_m", positive=True)
    k = validate_finite(params.get("rate_const_per_m_s", 0.5), "rate_const_per_m_s", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(a0, b0),
        rhs=lambda _t, y: (-k * y[0] * y[1], k * y[0] * y[1]),
        state_names=("conc_a_m", "conc_b_m"),
        invariant_fn=lambda _t, y: y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_luria_delbruck_growth(duration_s: float = 10.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    w0 = validate_finite(params.get("n0_cells", 1.0e3), "n0_cells", positive=True)
    r = validate_finite(params.get("growth_rate_per_h", 1.0), "growth_rate_per_h", positive=True)
    mu = validate_finite(params.get("mutation_rate_per_div", 1.0e-5), "mutation_rate_per_div", positive=True)
    if mu >= 1.0:
        raise ValueError("mutation_rate_per_div must be < 1.0")
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(w0, 0.0),
        rhs=lambda _t, y: (r * (1.0 - mu) * y[0], r * mu * y[0] + r * y[1]),
        state_names=("wildtype_cells", "mutant_cells"),
        invariant_fn=lambda t, y: (y[0] + y[1]) * math.exp(-r * t),
        sample_count=sample_count,
    )


def _sim_windkessel_cardiac_cycle(duration_s: float = 0.8, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    p0 = validate_finite(params.get("diastolic_p0_mmhg", 80.0), "diastolic_p0_mmhg", positive=True)
    r_p = validate_finite(params.get("peripheral_resistance_mmhg_s_ml", 1.0), "peripheral_resistance_mmhg_s_ml", positive=True)
    c_art = validate_finite(params.get("arterial_compliance_ml_mmhg", 1.5), "arterial_compliance_ml_mmhg", positive=True)
    t_sys = validate_finite(params.get("systole_duration_s", 0.3), "systole_duration_s", positive=True)
    q_peak = validate_finite(params.get("peak_inflow_ml_s", 350.0), "peak_inflow_ml_s", nonnegative=True)

    def q_in(t_val: float) -> float:
        return q_peak * math.sin((math.pi * t_val) / t_sys) if 0.0 <= t_val <= t_sys else 0.0

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(p0, 0.0, 0.0),
        rhs=lambda t, y: (
            (q_in(t) - y[0] / r_p) / c_art,
            q_in(t),
            y[0] / r_p,
        ),
        state_names=("pressure_mmhg", "inflow_volume_ml", "outflow_volume_ml"),
        invariant_fn=lambda _t, y: c_art * y[0] - y[1] + y[2],
        sample_count=sample_count,
    )


def _sim_water_wave_packet_sweep(duration_s: float = 400.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    k_max = validate_finite(duration_s, "duration_s", positive=True)
    k_min = validate_finite(params.get("k_min_per_m", 1.0), "k_min_per_m", positive=True)
    if k_min >= k_max:
        raise ValueError("k_min_per_m must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    h = validate_finite(params.get("depth_m", 10.0), "depth_m", positive=True)
    sigma = validate_finite(params.get("surface_tension_n_m", 0.0728), "surface_tension_n_m", nonnegative=True)
    rho = validate_finite(params.get("density_kg_m3", 1000.0), "density_kg_m3", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    sig_rho = sigma / rho

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    c_phase = 0.0
    c_group = 0.0
    for step in range(n_steps + 1):
        k = k_min + ((k_max - k_min) * step) / n_steps
        tanh_kh = math.tanh(k * h)
        sech2 = 1.0 - tanh_kh * tanh_kh
        omega = math.sqrt((g * k + sig_rho * (k ** 3)) * tanh_kh)
        c_phase = omega / k
        domega2_dk = (g + 3.0 * sig_rho * k * k) * tanh_kh + (g * k + sig_rho * (k ** 3)) * h * sech2
        c_group = domega2_dk / (2.0 * omega)
        if step in sample_idx:
            samples.append({"wavenumber_per_m": k, "phase_velocity_mps": c_phase, "group_velocity_mps": c_group})

    return {
        "final_phase_velocity_mps": c_phase,
        "final_group_velocity_mps": c_group,
        "samples": samples,
    }


EXAM_SIMS = {
    "helmholtz_axial_field_profile": _sim_helmholtz_axial_field,
    "coriolis_deflection_sim": _sim_coriolis_deflection,
    "autocatalytic_reaction_sim": _sim_autocatalytic_reaction,
    "luria_delbruck_growth_sim": _sim_luria_delbruck_growth,
    "windkessel_cardiac_cycle_sim": _sim_windkessel_cardiac_cycle,
    "water_wave_packet_sweep": _sim_water_wave_packet_sweep,
}
