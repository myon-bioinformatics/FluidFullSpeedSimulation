"""Generalized exam simulations for the Curzon-Ahlborn to Reynolds-pipe wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_curzon_ahlborn_temp_sweep(duration_s: float = 1500.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    th_max = validate_finite(duration_s, "duration_s", positive=True)
    tc = validate_finite(params.get("t_cold_k", 300.0), "t_cold_k", positive=True)
    th_min = validate_finite(params.get("t_hot_min_k", 400.0), "t_hot_min_k", positive=True)
    if th_min <= tc or th_min >= th_max:
        raise ValueError("t_hot_min_k must satisfy t_cold_k < t_hot_min_k < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    kappa = validate_finite(params.get("conductance_w_k", 100.0), "conductance_w_k", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_carnot_margin = float("inf")
    eta_ca = 0.0
    p_max = 0.0
    for step in range(n_steps + 1):
        th = th_min + ((th_max - th_min) * step) / n_steps
        eta_c = 1.0 - (tc / th)
        eta_ca = 1.0 - math.sqrt(tc / th)
        p_max = 0.25 * kappa * ((math.sqrt(th) - math.sqrt(tc)) ** 2)
        min_carnot_margin = min(min_carnot_margin, eta_c - eta_ca)
        if step in sample_idx:
            samples.append({"t_hot_k": th, "curzon_ahlborn_efficiency": eta_ca, "max_power_w": p_max})

    return {
        "final_curzon_ahlborn_efficiency": eta_ca,
        "final_max_power_w": p_max,
        "min_carnot_margin": min_carnot_margin,
        "samples": samples,
    }


def _sim_betatron_orbit(duration_s: float = 0.005, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r0 = validate_finite(params.get("orbit_radius_m", 0.5), "orbit_radius_m", positive=True)
    dbar_b_dt = validate_finite(params.get("avg_b_rate_t_s", 120.0), "avg_b_rate_t_s", nonnegative=True)
    q = validate_finite(params.get("charge_c", 1.602176634e-19), "charge_c", positive=True)
    e_theta = 0.5 * r0 * dbar_b_dt
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0),
        rhs=lambda _t, _y: (
            q * e_theta,
            0.5 * dbar_b_dt,
        ),
        state_names=("orbit_momentum_kg_mps", "orbit_b_t"),
        invariant_fn=lambda _t, y: y[0] - q * r0 * y[1],
        sample_count=sample_count,
    )


def _sim_mrna_transcription(duration_s: float = 15000.0, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    km = validate_finite(params.get("transcription_rate_per_s", 0.05), "transcription_rate_per_s", nonnegative=True)
    gm = validate_finite(params.get("mrna_decay_per_s", 0.002), "mrna_decay_per_s", positive=True)
    kp = validate_finite(params.get("translation_rate_per_s", 0.2), "translation_rate_per_s", nonnegative=True)
    gp = validate_finite(params.get("protein_decay_per_s", 0.0005), "protein_decay_per_s", positive=True)
    res = run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0),
        rhs=lambda _t, y: (
            km - gm * y[0],
            kp * y[0] - gp * y[1],
        ),
        state_names=("mrna_count", "protein_count"),
        invariant_fn=lambda _t, _y: 0.0,
        sample_count=sample_count,
    )
    res["steady_mrna"] = km / gm
    res["steady_protein"] = (kp / gp) * (km / gm)
    return res


def _sim_renal_glucose_titration_sweep(duration_s: float = 5.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    pg_max = validate_finite(duration_s, "duration_s", positive=True)
    pg_min = validate_finite(params.get("pg_min_mg_ml", 0.5), "pg_min_mg_ml", positive=True)
    if pg_min >= pg_max:
        raise ValueError("pg_min_mg_ml must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    gfr = validate_finite(params.get("gfr_ml_min", 125.0), "gfr_ml_min", positive=True)
    tm = validate_finite(params.get("tm_glucose_mg_min", 375.0), "tm_glucose_mg_min", nonnegative=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_balance_err = 0.0
    excreted = 0.0
    for step in range(n_steps + 1):
        pg = pg_min + ((pg_max - pg_min) * step) / n_steps
        filtered = gfr * pg
        reabsorbed = min(filtered, tm)
        excreted = filtered - reabsorbed
        max_balance_err = max(max_balance_err, abs(filtered - (reabsorbed + excreted)))
        if step in sample_idx:
            samples.append({
                "plasma_glucose_mg_ml": pg,
                "filtered_load_mg_min": filtered,
                "reabsorbed_mg_min": reabsorbed,
                "excreted_mg_min": excreted,
            })

    return {
        "final_excreted_mg_min": excreted,
        "max_mass_balance_error": max_balance_err,
        "samples": samples,
    }


def _sim_brunt_vaisala_oscillation(duration_s: float = 600.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t0 = validate_finite(params.get("ref_temp_k", 280.0), "ref_temp_k", positive=True)
    dt_dz = validate_finite(params.get("lapse_rate_dt_dz_k_m", -0.0065), "lapse_rate_dt_dz_k_m")
    gamma_d = validate_finite(params.get("dry_adiabatic_lapse_k_m", 0.0098), "dry_adiabatic_lapse_k_m", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    n_sq = (g / t0) * (dt_dz + gamma_d)
    if n_sq <= 0.0:
        raise ValueError("atmosphere must be statically stable")
    z0 = validate_finite(params.get("initial_displacement_m", 100.0), "initial_displacement_m")
    w0 = validate_finite(params.get("initial_w_mps", 0.0), "initial_w_mps")
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(z0, w0),
        rhs=lambda _t, y: (y[1], -n_sq * y[0]),
        state_names=("displacement_m", "vertical_velocity_mps"),
        invariant_fn=lambda _t, y: 0.5 * y[1] * y[1] + 0.5 * n_sq * y[0] * y[0],
        sample_count=sample_count,
    )


def _sim_reynolds_velocity_sweep(duration_s: float = 0.1, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_max = validate_finite(duration_s, "duration_s", positive=True)
    v_min = validate_finite(params.get("v_min_mps", 0.005), "v_min_mps", positive=True)
    if v_min >= v_max:
        raise ValueError("v_min_mps must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    d = validate_finite(params.get("diameter_m", 0.02), "diameter_m", positive=True)
    rho = validate_finite(params.get("density_kg_m3", 1000.0), "density_kg_m3", positive=True)
    mu = validate_finite(params.get("viscosity_pa_s", 1.0e-3), "viscosity_pa_s", positive=True)

    poiseuille_coeff = (32.0 * mu) / (d * d)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_laminar_err = 0.0
    dp_dl = 0.0
    re = 0.0
    for step in range(n_steps + 1):
        v = v_min + ((v_max - v_min) * step) / n_steps
        re = (rho * v * d) / mu
        f_darcy = (64.0 / re) if re < 2300.0 else (0.3164 * (re ** -0.25))
        dp_dl = f_darcy * (rho * v * v) / (2.0 * d)
        if re < 2300.0:
            max_laminar_err = max(max_laminar_err, abs(dp_dl - poiseuille_coeff * v))
        if step in sample_idx:
            samples.append({"velocity_mps": v, "reynolds_number": re, "pressure_gradient_pa_m": dp_dl})

    return {
        "final_reynolds_number": re,
        "final_pressure_gradient_pa_m": dp_dl,
        "max_laminar_linearity_error": max_laminar_err,
        "samples": samples,
    }


EXAM_SIMS = {
    "curzon_ahlborn_temp_sweep": _sim_curzon_ahlborn_temp_sweep,
    "betatron_orbit_sim": _sim_betatron_orbit,
    "mrna_transcription_sim": _sim_mrna_transcription,
    "renal_glucose_titration_sweep": _sim_renal_glucose_titration_sweep,
    "brunt_vaisala_oscillation_sim": _sim_brunt_vaisala_oscillation,
    "reynolds_velocity_sweep": _sim_reynolds_velocity_sweep,
}
