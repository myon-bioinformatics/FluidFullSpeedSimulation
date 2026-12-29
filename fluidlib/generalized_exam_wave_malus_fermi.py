"""Generalized exam simulations for the Malus-polarizer to Fermi-Dirac wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import EARTH_OMEGA_RAD_S, E_CHARGE, K_BOLTZMANN, STANDARD_GRAVITY_MPS2

from fluidlib.generalized_exam_engine import run_generalized_rk4
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_malus_polarizer_cascade_sweep(duration_s: float = 90.0, steps: int = 30, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    theta_deg = validate_finite(duration_s, "duration_s", positive=True)
    n_max = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    i0 = validate_finite(params.get("incident_intensity", 1.0), "incident_intensity", positive=True)
    theta_rad = math.radians(theta_deg)

    sample_idx = sample_indices(n_max, n_samples)
    samples: list[dict[str, float]] = []
    trans = 0.0
    for step in range(n_max + 1):
        n_plates = max(1, step)
        step_rad = theta_rad / n_plates
        trans = (math.cos(step_rad) ** 2) ** n_plates
        if step in sample_idx:
            samples.append({"num_polarizers": float(n_plates), "transmittance": trans, "transmitted_intensity": i0 * trans})

    return {
        "final_transmittance": trans,
        "final_transmitted_intensity": i0 * trans,
        "samples": samples,
    }


def _sim_dielectric_insertion_sweep(duration_s: float = 0.1, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    c0 = validate_finite(params.get("empty_capacitance_f", 1.0e-10), "empty_capacitance_f", positive=True)
    kappa = validate_finite(params.get("dielectric_kappa", 4.0), "dielectric_kappa", positive=True)
    if kappa < 1.0:
        raise ValueError("dielectric_kappa must be >= 1.0")
    v = validate_finite(params.get("voltage_v", 100.0), "voltage_v", nonnegative=True)

    force = 0.5 * c0 * ((kappa - 1.0) / length) * v * v
    u0 = 0.5 * c0 * v * v
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_work_err = 0.0
    energy_x = u0
    for step in range(n_steps + 1):
        x = (length * step) / n_steps
        cap_x = c0 * (1.0 + (kappa - 1.0) * (x / length))
        energy_x = 0.5 * cap_x * v * v
        work_err = abs((energy_x - u0) - force * x)
        max_work_err = max(max_work_err, work_err)
        if step in sample_idx:
            samples.append({"insertion_depth_m": x, "capacitance_f": cap_x, "stored_energy_j": energy_x})

    return {
        "final_stored_energy_j": energy_x,
        "pulling_force_n": force,
        "max_work_energy_error": max_work_err,
        "samples": samples,
    }


def _sim_scatchard_titration_sweep(duration_s: float = 100.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    lig_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r_tot = validate_finite(params.get("receptor_nm", 10.0), "receptor_nm", positive=True)
    n_sites = validate_positive_int(params.get("sites_n", 2), "sites_n")
    kd = validate_finite(params.get("kd_nm", 10.0), "kd_nm", positive=True)
    b_max = n_sites * r_tot

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_scatchard_err = 0.0
    sat = 0.0
    for step in range(n_steps + 1):
        lig = (lig_max * step) / n_steps
        sat = lig / (kd + lig)
        bound = b_max * sat
        if lig > 0.0:
            ratio_obs = bound / lig
            ratio_lin = (b_max - bound) / kd
            max_scatchard_err = max(max_scatchard_err, abs(ratio_obs - ratio_lin))
        if step in sample_idx:
            samples.append({"free_ligand_nm": lig, "bound_ligand_nm": bound, "fractional_saturation": sat})

    return {
        "final_fractional_saturation": sat,
        "max_scatchard_residual": max_scatchard_err,
        "samples": samples,
    }


def _sim_bicarbonate_pco2_sweep(duration_s: float = 80.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    pco2_max = validate_finite(duration_s, "duration_s", positive=True)
    pco2_min = validate_finite(params.get("pco2_min_mmhg", 20.0), "pco2_min_mmhg", positive=True)
    if pco2_min >= pco2_max:
        raise ValueError("pco2_min_mmhg must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    hco3 = validate_finite(params.get("bicarbonate_mm", 24.0), "bicarbonate_mm", positive=True)
    alpha = validate_finite(params.get("solubility_mm_mmhg", 0.03), "solubility_mm_mmhg", positive=True)
    pka = validate_finite(params.get("pka", 6.1), "pka")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_consistency_err = 0.0
    ph_val = 7.4
    for step in range(n_steps + 1):
        pco2 = pco2_min + ((pco2_max - pco2_min) * step) / n_steps
        ph_val = pka + math.log10(hco3 / (alpha * pco2))
        h_plus_m = 10.0 ** (-ph_val)
        max_consistency_err = max(max_consistency_err, abs(ph_val + math.log10(h_plus_m)))
        if step in sample_idx:
            samples.append({"pco2_mmhg": pco2, "ph": ph_val, "h_plus_nm": h_plus_m * 1.0e9})

    return {
        "final_ph": ph_val,
        "max_ph_consistency_error": max_consistency_err,
        "samples": samples,
    }


def _sim_thermal_wind_altitude_sweep(duration_s: float = 5000.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    lat = validate_finite(params.get("latitude_deg", 45.0), "latitude_deg")
    if lat == 0.0 or abs(lat) > 90.0:
        raise ValueError("latitude_deg must be non-zero in [-90, 90]")
    dt_dy = validate_finite(params.get("meridional_temp_grad_k_m", -8.0e-6), "meridional_temp_grad_k_m")
    t0 = validate_finite(params.get("ref_temp_k", 270.0), "ref_temp_k", positive=True)
    u0 = validate_finite(params.get("surface_u_mps", 5.0), "surface_u_mps")
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)
    f_cor = 2.0 * EARTH_OMEGA_RAD_S * math.sin(math.radians(lat))
    du_dz = -(g / (f_cor * t0)) * dt_dy
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(u0,),
        rhs=lambda _z, _y: (du_dz,),
        state_names=("zonal_wind_mps",),
        invariant_fn=lambda z, y: y[0] - (u0 + du_dz * z),
        sample_count=sample_count,
    )


def _sim_fermi_dirac_energy_sweep(duration_s: float = 0.2, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    half_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    mu = validate_finite(params.get("fermi_ev", 0.0), "fermi_ev")
    temp = validate_finite(params.get("temperature_k", 300.0), "temperature_k", positive=True)
    kb_ev_k = K_BOLTZMANN / E_CHARGE
    kt = kb_ev_k * temp

    def fermi(e_val: float) -> float:
        x = (e_val - mu) / kt
        if x > 500.0:
            return 0.0
        if x < -500.0:
            return 1.0
        return 1.0 / (1.0 + math.exp(x))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_sym_err = 0.0
    occ = 0.5
    for step in range(n_steps + 1):
        delta = -half_span + (2.0 * half_span * step) / n_steps
        e_val = mu + delta
        occ = fermi(e_val)
        occ_mirror = fermi(mu - delta)
        max_sym_err = max(max_sym_err, abs((occ + occ_mirror) - 1.0))
        if step in sample_idx:
            samples.append({"energy_ev": e_val, "occupation_probability": occ})

    return {
        "final_occupation_probability": occ,
        "max_particle_hole_symmetry_error": max_sym_err,
        "samples": samples,
    }


EXAM_SIMS = {
    "malus_polarizer_cascade_sweep": _sim_malus_polarizer_cascade_sweep,
    "dielectric_insertion_sweep": _sim_dielectric_insertion_sweep,
    "scatchard_titration_sweep": _sim_scatchard_titration_sweep,
    "bicarbonate_pco2_sweep": _sim_bicarbonate_pco2_sweep,
    "thermal_wind_altitude_sweep": _sim_thermal_wind_altitude_sweep,
    "fermi_dirac_energy_sweep": _sim_fermi_dirac_energy_sweep,
}
