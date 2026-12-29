"""Generalized exam-science wave: viscoelastic_maxwell_sim and 5 more systems.

One module per wave, auto-discovered by ``generalized_exam_suite`` via the
``generalized_exam_wave_`` prefix; adding a wave must not edit the suite,
the catalog, or the shared catalog test. ``EXAM_SIMS`` maps system_id to
the simulation function; duplicate system_ids fail at import time.
"""

import math
from typing import Any

from fluidlib.exam_science_common import EPSILON_0, G_GRAV, SOLAR_MASS_KG
from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def _sim_viscoelastic_maxwell(duration_s: float = 2.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_mod = validate_finite(params.get("modulus_pa", 1.0e6), "modulus_pa", positive=True)
    eta = validate_finite(params.get("viscosity_pa_s", 2.0e6), "viscosity_pa_s", positive=True)
    eps0 = validate_finite(params.get("initial_strain", 0.01), "initial_strain", nonnegative=True)
    tau = eta / e_mod
    sigma0 = e_mod * eps0
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(sigma0, 0.0),
        rhs=lambda _t, y: (-y[0] / tau, (y[0] * y[0]) / eta),
        state_names=("stress_pa", "dissipated_energy_j_m3"),
        invariant_fn=lambda _t, y: 0.5 * (y[0] * y[0]) / e_mod + y[1],
        sample_count=sample_count,
    )


def _sim_dielectric_capacitor_sweep(duration_s: float = 0.1, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    l_p = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    w_p = validate_finite(params.get("plate_width_m", 0.1), "plate_width_m", positive=True)
    d_p = validate_finite(params.get("plate_gap_m", 0.002), "plate_gap_m", positive=True)
    kappa = validate_finite(params.get("dielectric_kappa", 4.0), "dielectric_kappa", positive=True)
    if kappa < 1.0:
        raise ValueError("dielectric_kappa must be >= 1.0")
    v0 = validate_finite(params.get("voltage_v", 100.0), "voltage_v", nonnegative=True)
    eps0 = EPSILON_0
    c0 = ((eps0 * w_p) / d_p) * l_p
    u0 = 0.5 * c0 * v0 * v0
    f_pull = 0.5 * ((eps0 * w_p) / d_p) * (kappa - 1.0) * v0 * v0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    u_x = u0
    for step in range(n_steps + 1):
        x = (l_p * step) / n_steps
        c_x = ((eps0 * w_p) / d_p) * (l_p + (kappa - 1.0) * x)
        u_x = 0.5 * c_x * v0 * v0
        w_batt = (c_x - c0) * v0 * v0
        w_mech = f_pull * x
        max_err = max(max_err, abs(w_batt - ((u_x - u0) + w_mech)))
        if step in sample_idx:
            samples.append({"insertion_x_m": x, "capacitance_f": c_x, "stored_energy_j": u_x})

    return {
        "final_stored_energy_j": u_x,
        "pull_force_n": f_pull,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_beer_lambert_depth(duration_s: float = 1.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    eps = validate_finite(params.get("molar_absorptivity_l_mol_cm", 1500.0), "molar_absorptivity_l_mol_cm", nonnegative=True)
    conc = validate_finite(params.get("conc_mol_l", 0.001), "conc_mol_l", nonnegative=True)
    i0 = validate_finite(params.get("incident_flux_w_m2", 100.0), "incident_flux_w_m2", nonnegative=True)
    k_abs = math.log(10.0) * eps * conc
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(i0, 0.0),
        rhs=lambda _z, y: (-k_abs * y[0], k_abs * y[0]),
        state_names=("transmitted_flux_w_m2", "absorbed_flux_w_m2"),
        invariant_fn=lambda _z, y: y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_bergman_glucose_insulin(duration_s: float = 120.0, steps: int = 240, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    g_b = validate_finite(params.get("basal_glucose_mg_dl", 90.0), "basal_glucose_mg_dl", positive=True)
    g0 = validate_finite(params.get("initial_glucose_mg_dl", 220.0), "initial_glucose_mg_dl", positive=True)
    s_g = validate_finite(params.get("glucose_effectiveness_per_min", 0.02), "glucose_effectiveness_per_min", positive=True)
    p2 = validate_finite(params.get("p2_per_min", 0.025), "p2_per_min", positive=True)
    p3 = validate_finite(params.get("p3_per_min2_mu_ml", 1.3e-5), "p3_per_min2_mu_ml", nonnegative=True)
    i_ex = validate_finite(params.get("insulin_excess_mu_ml", 30.0), "insulin_excess_mu_ml", nonnegative=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(g0, 0.0, 0.0),
        rhs=lambda _t, y: (
            -(s_g + y[1]) * y[0] + s_g * g_b,
            -p2 * y[1] + p3 * i_ex,
            (s_g + y[1]) * y[0],
        ),
        state_names=("glucose_mg_dl", "remote_insulin_per_min", "cleared_glucose_mg_dl"),
        invariant_fn=lambda t, y: y[0] + y[2] - s_g * g_b * t,
        sample_count=sample_count,
    )


def _sim_seir_epidemic(duration_s: float = 60.0, steps: int = 240, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    beta = validate_finite(params.get("beta_per_day", 0.5), "beta_per_day", nonnegative=True)
    sigma = validate_finite(params.get("sigma_per_day", 0.2), "sigma_per_day", positive=True)
    gamma = validate_finite(params.get("gamma_per_day", 0.1), "gamma_per_day", positive=True)
    n_pop = validate_finite(params.get("population", 1000.0), "population", positive=True)
    i0 = validate_finite(params.get("i0", 1.0), "i0", positive=True)
    if i0 >= n_pop:
        raise ValueError("i0 must be < population")
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(n_pop - i0, 0.0, i0, 0.0),
        rhs=lambda _t, y: (
            -(beta * y[0] * y[2]) / n_pop,
            (beta * y[0] * y[2]) / n_pop - sigma * y[1],
            sigma * y[1] - gamma * y[2],
            gamma * y[2],
        ),
        state_names=("susceptible", "exposed", "infected", "recovered"),
        invariant_fn=lambda _t, y: y[0] + y[1] + y[2] + y[3],
        sample_count=sample_count,
    )


def _sim_eddington_radiation_sweep(duration_s: float = 1.5, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_gamma = validate_finite(duration_s, "duration_s", positive=True)
    min_gamma = validate_finite(params.get("min_gamma", 0.1), "min_gamma", nonnegative=True)
    if min_gamma >= max_gamma:
        raise ValueError("min_gamma must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mass = validate_finite(params.get("stellar_mass_kg", SOLAR_MASS_KG), "stellar_mass_kg", positive=True)
    r_ref = validate_finite(params.get("radius_m", 6.9634e8), "radius_m", positive=True)
    g_grav = (G_GRAV * mass) / (r_ref * r_ref)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    net_acc = 0.0
    for step in range(n_steps + 1):
        gam = min_gamma + ((max_gamma - min_gamma) * step) / n_steps
        net_acc = g_grav * (gam - 1.0)
        if step in sample_idx:
            samples.append({"eddington_ratio": gam, "net_outward_accel_mps2": net_acc})

    return {
        "surface_gravity_mps2": g_grav,
        "final_net_outward_accel_mps2": net_acc,
        "samples": samples,
    }


EXAM_SIMS = {
    "viscoelastic_maxwell_sim": _sim_viscoelastic_maxwell,
    "dielectric_capacitor_sweep": _sim_dielectric_capacitor_sweep,
    "beer_lambert_depth_profile": _sim_beer_lambert_depth,
    "bergman_glucose_insulin_sim": _sim_bergman_glucose_insulin,
    "seir_epidemic_sim": _sim_seir_epidemic,
    "eddington_radiation_sweep": _sim_eddington_radiation_sweep,
}
