"""Generalized exam simulations for the Rayleigh-scattering to Shockley-diode wave.

Auto-discovered by generalized_exam_suite.
"""
import math
from typing import Any

from fluidlib.exam_science_common import E_CHARGE, K_BOLTZMANN, STANDARD_GRAVITY_MPS2

from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int, validate_positive_int


def _sim_rayleigh_wavelength_sweep(duration_s: float = 7.0e-7, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    lam_max = validate_finite(duration_s, "duration_s", positive=True)
    lam_min = validate_finite(params.get("lam_min_m", 4.0e-7), "lam_min_m", positive=True)
    if lam_min >= lam_max:
        raise ValueError("lam_min_m must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam0 = validate_finite(params.get("ref_wavelength_m", 5.5e-7), "ref_wavelength_m", positive=True)
    tau0 = validate_finite(params.get("ref_optical_depth", 0.1), "ref_optical_depth", nonnegative=True)

    target_const = tau0 * (lam0 ** 4)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_scale_rel_err = 0.0
    trans = 1.0
    for step in range(n_steps + 1):
        lam = lam_min + ((lam_max - lam_min) * step) / n_steps
        tau = tau0 * ((lam0 / lam) ** 4)
        trans = math.exp(-tau)
        if target_const > 0.0:
            max_scale_rel_err = max(max_scale_rel_err, abs(tau * (lam ** 4) - target_const) / target_const)
        if step in sample_idx:
            samples.append({"wavelength_m": lam, "optical_depth": tau, "transmittance": trans})

    return {
        "final_transmittance": trans,
        "max_scaling_rel_error": max_scale_rel_err,
        "samples": samples,
    }


def _sim_physical_pendulum_pivot_sweep(duration_s: float = 0.8, steps: int = 160, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_max = validate_finite(duration_s, "duration_s", positive=True)
    d_min = validate_finite(params.get("d_min_m", 0.05), "d_min_m", positive=True)
    if d_min >= d_max:
        raise ValueError("d_min_m must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    m = validate_finite(params.get("mass_kg", 2.0), "mass_kg", positive=True)
    i_cm = validate_finite(params.get("i_cm_kg_m2", 0.125), "i_cm_kg_m2", positive=True)
    g = validate_finite(params.get("gravity_mps2", STANDARD_GRAVITY_MPS2), "gravity_mps2", positive=True)

    d_opt = math.sqrt(i_cm / m)
    analytic_min_period = 2.0 * math.pi * math.sqrt((2.0 * d_opt) / g)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_period = float("inf")
    for step in range(n_steps + 1):
        d = d_min + ((d_max - d_min) * step) / n_steps
        i_tot = i_cm + m * d * d
        omega = math.sqrt((m * g * d) / i_tot)
        period = (2.0 * math.pi) / omega
        min_period = min(min_period, period)
        if step in sample_idx:
            samples.append({"pivot_distance_m": d, "period_s": period, "moment_of_inertia_kg_m2": i_tot})

    return {
        "observed_min_period_s": min_period,
        "analytic_min_period_s": analytic_min_period,
        "samples": samples,
    }


def _sim_langmuir_hinshelwood_pressure_sweep(duration_s: float = 12.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    pa_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    pb = validate_finite(params.get("pressure_b_pa", 1.0), "pressure_b_pa", nonnegative=True)
    ka = validate_finite(params.get("k_ads_a_per_pa", 0.5), "k_ads_a_per_pa", positive=True)
    kb = validate_finite(params.get("k_ads_b_per_pa", 1.0), "k_ads_b_per_pa", positive=True)
    k_cat = validate_finite(params.get("rate_const", 10.0), "rate_const", positive=True)

    pa_opt = (1.0 + kb * pb) / ka
    denom_opt = 1.0 + ka * pa_opt + kb * pb
    analytic_peak_rate = k_cat * ((ka * pa_opt) / denom_opt) * ((kb * pb) / denom_opt)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_site_err = 0.0
    max_rate = 0.0
    for step in range(n_steps + 1):
        pa = (pa_max * step) / n_steps
        denom = 1.0 + ka * pa + kb * pb
        theta_a = (ka * pa) / denom
        theta_b = (kb * pb) / denom
        theta_vac = 1.0 / denom
        rate = k_cat * theta_a * theta_b
        max_rate = max(max_rate, rate)
        max_site_err = max(max_site_err, abs((theta_a + theta_b + theta_vac) - 1.0))
        if step in sample_idx:
            samples.append({"pressure_a_pa": pa, "reaction_rate": rate, "coverage_a": theta_a})

    return {
        "observed_peak_rate": max_rate,
        "analytic_peak_rate": analytic_peak_rate,
        "max_site_conservation_error": max_site_err,
        "samples": samples,
    }


def _sim_starling_capillary_length_sweep(duration_s: float = 1.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    frac_max = validate_finite(duration_s, "duration_s", positive=True)
    if frac_max > 1.0:
        raise ValueError("duration_s (max axial_fraction) must be <= 1.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    pc_a = validate_finite(params.get("pc_arteriolar_mmhg", 35.0), "pc_arteriolar_mmhg", nonnegative=True)
    pc_v = validate_finite(params.get("pc_venular_mmhg", 15.0), "pc_venular_mmhg", nonnegative=True)
    if pc_v > pc_a:
        raise ValueError("pc_venular_mmhg must be <= pc_arteriolar_mmhg")
    pi_c = validate_finite(params.get("pi_capillary_mmhg", 25.0), "pi_capillary_mmhg", nonnegative=True)
    p_i = validate_finite(params.get("p_interstitial_mmhg", 0.0), "p_interstitial_mmhg")
    pi_i = validate_finite(params.get("pi_interstitial_mmhg", 3.0), "pi_interstitial_mmhg", nonnegative=True)
    sigma = validate_finite(params.get("reflection_sigma", 0.9), "reflection_sigma", nonnegative=True)
    if sigma > 1.0:
        raise ValueError("reflection_sigma must be <= 1.0")
    kf = validate_finite(params.get("filtration_kf", 0.1), "filtration_kf", positive=True)

    oncotic_pull = sigma * (pi_c - pi_i)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    net_flux_sum = 0.0
    for step in range(n_steps + 1):
        frac = (frac_max * step) / n_steps
        pc = pc_a - (pc_a - pc_v) * frac
        nfp = (pc - p_i) - oncotic_pull
        flux = kf * nfp
        weight = 0.5 if step in (0, n_steps) else 1.0
        net_flux_sum += weight * flux * (frac_max / n_steps)
        if step in sample_idx:
            samples.append({"axial_fraction": frac, "net_filtration_pressure_mmhg": nfp, "filtration_flux": flux})

    pc_mid = 0.5 * (pc_a + (pc_a - (pc_a - pc_v) * frac_max))
    analytic_net_flux = kf * ((pc_mid - p_i) - oncotic_pull) * frac_max
    return {
        "integrated_net_flux": net_flux_sum,
        "analytic_net_flux": analytic_net_flux,
        "max_quadrature_error": abs(net_flux_sum - analytic_net_flux),
        "samples": samples,
    }


def _sim_dupuit_aquifer_profile_sweep(duration_s: float = 100.0, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    h1 = validate_finite(params.get("head_left_m", 10.0), "head_left_m", positive=True)
    h2 = validate_finite(params.get("head_right_m", 4.0), "head_right_m", positive=True)
    k_hyd = validate_finite(params.get("hydraulic_k_mps", 1.0e-4), "hydraulic_k_mps", positive=True)

    q_true = (k_hyd * (h1 * h1 - h2 * h2)) / (2.0 * length)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_flux_err = 0.0
    h_x = h1
    for step in range(n_steps + 1):
        x = (length * step) / n_steps
        h_x = math.sqrt(h1 * h1 - (h1 * h1 - h2 * h2) * (x / length))
        dh_dx = -(h1 * h1 - h2 * h2) / (2.0 * length * h_x)
        q_local = -k_hyd * h_x * dh_dx
        max_flux_err = max(max_flux_err, abs(q_local - q_true))
        if step in sample_idx:
            samples.append({"x_m": x, "water_table_head_m": h_x})

    return {
        "final_head_m": h_x,
        "unit_discharge_m2_s": q_true,
        "max_flux_error": max_flux_err,
        "samples": samples,
    }


def _sim_shockley_diode_voltage_sweep(duration_s: float = 0.7, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_max = validate_finite(duration_s, "duration_s", positive=True)
    v_min = validate_finite(params.get("v_min_v", -0.2), "v_min_v")
    if v_min >= v_max:
        raise ValueError("v_min_v must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    i_s = validate_finite(params.get("saturation_current_a", 1.0e-12), "saturation_current_a", positive=True)
    n_id = validate_finite(params.get("ideality_n", 1.0), "ideality_n", positive=True)
    temp = validate_finite(params.get("temperature_k", 300.0), "temperature_k", positive=True)
    v_t = (n_id * K_BOLTZMANN * temp) / E_CHARGE
    if not math.isfinite(v_t) or v_t <= 0.0:
        raise ValueError("thermal voltage is outside representable range")
    if v_max / v_t > 100.0:
        raise ValueError("duration_s exceeds safe exponential range")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_cond_rel_err = 0.0
    current = 0.0
    for step in range(n_steps + 1):
        v = v_min + ((v_max - v_min) * step) / n_steps
        arg = v / v_t
        if not math.isfinite(arg) or arg > 100.0:
            raise ValueError("bias voltage exceeds safe exponential range")
        current = i_s * math.expm1(arg)
        # Do not recover the derivative from current + saturation current:
        # reverse bias rounds expm1(arg) to -1 long before exp(arg) underflows.
        g_dyn = (i_s / v_t) * math.exp(arg)
        # Algebraic roundoff check using a separately evaluated log form.
        try:
            g_expected = math.exp(math.log(i_s) - math.log(v_t) + arg)
        except OverflowError as exc:
            raise ValueError("dynamic conductance is outside representable range") from exc
        if not (math.isfinite(current) and math.isfinite(g_dyn)
                and g_dyn > 0.0 and math.isfinite(g_expected) and g_expected > 0.0):
            raise ValueError("dynamic conductance or current is outside representable range")
        rel_error = abs(g_dyn - g_expected) / g_expected
        if not math.isfinite(rel_error):
            raise ValueError("conductance comparison is outside representable range")
        max_cond_rel_err = max(max_cond_rel_err, rel_error)
        if step in sample_idx:
            samples.append({"bias_voltage_v": v, "diode_current_a": current, "dynamic_conductance_s": g_dyn})

    return {
        "final_diode_current_a": current,
        "max_conductance_rel_error": max_cond_rel_err,
        "samples": samples,
    }


EXAM_SIMS = {
    "rayleigh_wavelength_sweep": _sim_rayleigh_wavelength_sweep,
    "physical_pendulum_pivot_sweep": _sim_physical_pendulum_pivot_sweep,
    "langmuir_hinshelwood_pressure_sweep": _sim_langmuir_hinshelwood_pressure_sweep,
    "starling_capillary_length_sweep": _sim_starling_capillary_length_sweep,
    "dupuit_aquifer_profile_sweep": _sim_dupuit_aquifer_profile_sweep,
    "shockley_diode_voltage_sweep": _sim_shockley_diode_voltage_sweep,
}
