"""Generalized exam simulations for the relativistic-Doppler to Einstein-solid wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import H_PLANCK, K_BOLTZMANN, R_GAS

from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_relativistic_doppler_sweep(duration_s: float = 0.9, steps: int = 180, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    beta_max = validate_finite(duration_s, "duration_s", positive=True)
    if beta_max >= 1.0:
        raise ValueError("duration_s (beta_max) must be < 1.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam0 = validate_finite(params.get("rest_wavelength_m", 5.0e-7), "rest_wavelength_m", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_reciprocity_err = 0.0
    lam_obs = lam0
    z_val = 0.0
    for step in range(n_steps + 1):
        beta = (beta_max * step) / n_steps
        d_rec = math.sqrt((1.0 + beta) / (1.0 - beta))
        d_app = math.sqrt((1.0 - beta) / (1.0 + beta))
        lam_obs = lam0 * d_rec
        lam_app = lam0 * d_app
        z_val = d_rec - 1.0
        max_reciprocity_err = max(max_reciprocity_err, abs((lam_obs * lam_app) - (lam0 * lam0)))
        if step in sample_idx:
            samples.append({"beta": beta, "observed_wavelength_m": lam_obs, "redshift_z": z_val})

    return {
        "final_observed_wavelength_m": lam_obs,
        "final_redshift_z": z_val,
        "max_reciprocity_error": max_reciprocity_err,
        "samples": samples,
    }


def _sim_acid_base_titration_sweep(duration_s: float = 0.05, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    vb_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    ca = validate_finite(params.get("acid_conc_m", 0.1), "acid_conc_m", positive=True)
    va = validate_finite(params.get("acid_volume_l", 0.025), "acid_volume_l", positive=True)
    cb = validate_finite(params.get("base_conc_m", 0.1), "base_conc_m", positive=True)
    pka = validate_finite(params.get("pka", 4.756), "pka")
    kw = validate_finite(params.get("kw", 1.0e-14), "kw", positive=True)
    ka = 10.0 ** (-pka)

    def solve_ph(vb: float) -> tuple[float, float]:
        v_tot = va + vb
        ca_eff = (ca * va) / v_tot
        cb_eff = (cb * vb) / v_tot

        def residual(ph: float) -> float:
            h = 10.0 ** (-ph)
            return (h + cb_eff) - ((kw / h) + ca_eff * (ka / (h + ka)))

        lo, hi = 0.0, 14.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if residual(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        ph_val = 0.5 * (lo + hi)
        return ph_val, abs(residual(ph_val))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_charge_err = 0.0
    ph_val = 0.0
    for step in range(n_steps + 1):
        vb = (vb_max * step) / n_steps
        ph_val, err = solve_ph(vb)
        max_charge_err = max(max_charge_err, err)
        if step in sample_idx:
            samples.append({"base_volume_l": vb, "ph": ph_val})

    return {
        "final_ph": ph_val,
        "equivalence_volume_l": (ca * va) / cb,
        "max_charge_balance_error": max_charge_err,
        "samples": samples,
    }


def _sim_luria_delbruck_sweep(duration_s: float = 1.0e8, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    n_max = validate_finite(duration_s, "duration_s", positive=True)
    n_min = validate_finite(params.get("n_min", 1.0e6), "n_min", positive=True)
    if n_min >= n_max:
        raise ValueError("n_min must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mu = validate_finite(params.get("mutation_rate", 2.0e-8), "mutation_rate", positive=True)
    if mu >= 1.0:
        raise ValueError("mutation_rate must be < 1")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_recovery_err = 0.0
    p0 = 1.0
    for step in range(n_steps + 1):
        n_cells = n_min + ((n_max - n_min) * step) / n_steps
        m_events = mu * n_cells
        p0 = math.exp(-m_events)
        mu_est = -math.log(p0) / n_cells
        max_recovery_err = max(max_recovery_err, abs(mu_est - mu))
        if step in sample_idx:
            samples.append({"final_cells": n_cells, "p0_zero_fraction": p0, "expected_events": m_events})

    return {
        "final_p0_zero_fraction": p0,
        "max_rate_recovery_error": max_recovery_err,
        "samples": samples,
    }


def _sim_hill_muscle_force_velocity_sweep(duration_s: float = 100.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    f0 = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    a = validate_finite(params.get("hill_a_n", 25.0), "hill_a_n", positive=True)
    b = validate_finite(params.get("hill_b_mps", 0.3), "hill_b_mps", positive=True)

    rhs_const = (f0 + a) * b
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_power = 0.0
    max_hyperbolic_err = 0.0
    for step in range(n_steps + 1):
        f = (f0 * step) / n_steps
        v = (b * (f0 - f)) / (f + a)
        power = f * v
        max_power = max(max_power, power)
        max_hyperbolic_err = max(max_hyperbolic_err, abs(((f + a) * (v + b)) - rhs_const))
        if step in sample_idx:
            samples.append({"force_n": f, "velocity_mps": v, "power_w": power})

    f_opt = math.sqrt(a * (f0 + a)) - a
    v_opt = (b * (f0 - f_opt)) / (f_opt + a)
    return {
        "peak_power_w": max_power,
        "analytic_max_power_w": f_opt * v_opt,
        "max_hyperbolic_error": max_hyperbolic_err,
        "samples": samples,
    }


def _sim_eyring_temperature_sweep(duration_s: float = 380.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_max = validate_finite(duration_s, "duration_s", positive=True)
    t_min = validate_finite(params.get("t_min_k", 270.0), "t_min_k", positive=True)
    if t_min >= t_max:
        raise ValueError("t_min_k must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dh = validate_finite(params.get("delta_h_j_mol", 55000.0), "delta_h_j_mol")
    ds = validate_finite(params.get("delta_s_j_mol_k", -40.0), "delta_s_j_mol_k")
    kappa = validate_finite(params.get("transmission_kappa", 1.0), "transmission_kappa", positive=True)
    if kappa > 1.0:
        raise ValueError("transmission_kappa must be <= 1.0")

    kb = K_BOLTZMANN
    h_planck = H_PLANCK
    r_gas = R_GAS
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_eyring_err = 0.0
    rate_k = 0.0
    for step in range(n_steps + 1):
        temp = t_min + ((t_max - t_min) * step) / n_steps
        dg = dh - temp * ds
        rate_k = kappa * ((kb * temp) / h_planck) * math.exp(-dg / (r_gas * temp))
        lhs = math.log(rate_k / temp)
        rhs = math.log((kappa * kb) / h_planck) + (ds / r_gas) - (dh / (r_gas * temp))
        max_eyring_err = max(max_eyring_err, abs(lhs - rhs))
        if step in sample_idx:
            samples.append({"temperature_k": temp, "rate_constant_per_s": rate_k, "delta_g_j_mol": dg})

    return {
        "final_rate_constant_per_s": rate_k,
        "max_eyring_linearity_error": max_eyring_err,
        "samples": samples,
    }


def _sim_einstein_heat_capacity_sweep(duration_s: float = 1200.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_max = validate_finite(duration_s, "duration_s", positive=True)
    t_min = validate_finite(params.get("t_min_k", 40.0), "t_min_k", positive=True)
    if t_min >= t_max:
        raise ValueError("t_min_k must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    theta = validate_finite(params.get("einstein_temp_k", 240.0), "einstein_temp_k", positive=True)
    n_mol = validate_finite(params.get("moles", 1.0), "moles", positive=True)
    r_gas = R_GAS
    dulong_petit = 3.0 * n_mol * r_gas

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    cv = 0.0
    max_overshoot = 0.0
    for step in range(n_steps + 1):
        temp = t_min + ((t_max - t_min) * step) / n_steps
        x = theta / temp
        if x > 500.0:
            cv = 0.0
        else:
            ex = math.exp(x)
            ex_m1 = math.expm1(x)
            cv = dulong_petit * (x * x) * (ex / (ex_m1 * ex_m1))
        max_overshoot = max(max_overshoot, max(0.0, cv - dulong_petit))
        if step in sample_idx:
            samples.append({"temperature_k": temp, "heat_capacity_j_k": cv, "dulong_petit_fraction": cv / dulong_petit})

    return {
        "final_heat_capacity_j_k": cv,
        "dulong_petit_limit_j_k": dulong_petit,
        "max_dulong_petit_overshoot": max_overshoot,
        "samples": samples,
    }


EXAM_SIMS = {
    "relativistic_doppler_sweep": _sim_relativistic_doppler_sweep,
    "acid_base_titration_sweep": _sim_acid_base_titration_sweep,
    "luria_delbruck_sweep": _sim_luria_delbruck_sweep,
    "hill_muscle_force_velocity_sweep": _sim_hill_muscle_force_velocity_sweep,
    "eyring_temperature_sweep": _sim_eyring_temperature_sweep,
    "einstein_heat_capacity_sweep": _sim_einstein_heat_capacity_sweep,
}
