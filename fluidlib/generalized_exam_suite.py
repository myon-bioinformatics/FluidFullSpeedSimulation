"""Generalized RK4 and Velocity-Verlet simulation engine for Imperial Univ. science exam systems."""

import math
from collections.abc import Callable
from typing import Any

from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def run_generalized_rk4(
    *,
    duration_s: float,
    steps: int,
    initial_state: tuple[float, ...],
    rhs: Callable[[float, tuple[float, ...]], tuple[float, ...]],
    state_names: tuple[str, ...],
    invariant_fn: Callable[[float, tuple[float, ...]], float] | None = None,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Generic RK4 driver reusing fluidlib.rk4.rk4_step with invariant tracking and sampling."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if len(initial_state) != len(state_names) or not state_names:
        raise ValueError("state_names must match initial_state length")

    state = tuple(validate_finite(val, name) for val, name in zip(initial_state, state_names))
    dt = t_end / n_steps
    inv0 = validate_finite(invariant_fn(0.0, state), "initial_invariant") if invariant_fn is not None else None
    max_inv_err = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        row = {"time_s": 0.0}
        row.update({name: val for name, val in zip(state_names, state)})
        samples.append(row)

    for step in range(1, n_steps + 1):
        t_cur = (step - 1) * dt
        state = rk4_step(rhs, t_cur, state, dt)
        t_next = step * dt
        if invariant_fn is not None and inv0 is not None:
            inv_now = validate_finite(invariant_fn(t_next, state), "invariant")
            max_inv_err = max(max_inv_err, validate_finite(abs(inv_now - inv0), "invariant_error"))
        if step in sample_idx:
            row = {"time_s": t_next}
            row.update({name: val for name, val in zip(state_names, state)})
            samples.append(row)

    result: dict[str, Any] = {name: val for name, val in zip(state_names, state)}
    result["max_invariant_error"] = max_inv_err if inv0 is not None else None
    result["samples"] = samples
    return result


def run_generalized_verlet(
    *,
    duration_s: float,
    steps: int,
    q0: tuple[float, ...],
    v0: tuple[float, ...],
    accel_fn: Callable[[tuple[float, ...]], tuple[float, ...]],
    q_names: tuple[str, ...],
    v_names: tuple[str, ...],
    energy_fn: Callable[[tuple[float, ...], tuple[float, ...]], float],
    sample_count: int = 0,
) -> dict[str, Any]:
    """Generic Velocity-Verlet driver for conservative mechanical/orbital systems."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    if len(q0) != len(v0) or len(q0) != len(q_names) or len(v0) != len(v_names) or not q0:
        raise ValueError("q0, v0, q_names, v_names must have matching non-zero length")

    q = tuple(validate_finite(val, name) for val, name in zip(q0, q_names))
    v = tuple(validate_finite(val, name) for val, name in zip(v0, v_names))
    dt = t_end / n_steps
    e0 = validate_finite(energy_fn(q, v), "initial_energy")
    max_err = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        row = {"time_s": 0.0}
        row.update({name: val for name, val in zip(q_names, q)})
        row.update({name: val for name, val in zip(v_names, v)})
        samples.append(row)

    acc = accel_fn(q)
    for step in range(1, n_steps + 1):
        v_half = tuple(vi + 0.5 * dt * ai for vi, ai in zip(v, acc))
        q = tuple(qi + dt * vhi for qi, vhi in zip(q, v_half))
        acc_next = accel_fn(q)
        v = tuple(vhi + 0.5 * dt * ani for vhi, ani in zip(v_half, acc_next))
        acc = acc_next

        e_now = validate_finite(energy_fn(q, v), "energy")
        max_err = max(max_err, validate_finite(abs(e_now - e0), "energy_error"))
        if step in sample_idx:
            row = {"time_s": step * dt}
            row.update({name: val for name, val in zip(q_names, q)})
            row.update({name: val for name, val in zip(v_names, v)})
            samples.append(row)

    result: dict[str, Any] = {}
    result.update({name: val for name, val in zip(q_names, q)})
    result.update({name: val for name, val in zip(v_names, v)})
    result["initial_energy"] = e0
    result["max_energy_error"] = max_err
    result["samples"] = samples
    return result


def _sim_atwood_incline(duration_s: float = 2.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m1 = validate_finite(params.get("m1_kg", 3.0), "m1_kg", positive=True)
    m2 = validate_finite(params.get("m2_kg", 2.0), "m2_kg", positive=True)
    incline_deg = validate_finite(params.get("incline_deg", 90.0), "incline_deg", positive=True)
    if incline_deg > 90.0:
        raise ValueError("incline_deg must be <= 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    sin_th = math.sin(math.radians(incline_deg))
    acc = (m1 * sin_th - m2) * g / (m1 + m2)
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(0.0,),
        v0=(0.0,),
        accel_fn=lambda _q: (acc,),
        q_names=("displacement_m",),
        v_names=("velocity_mps",),
        energy_fn=lambda q, v: 0.5 * (m1 + m2) * v[0] * v[0] - (m1 * sin_th - m2) * g * q[0],
        sample_count=sample_count,
    )


def _sim_conical_pendulum(duration_s: float = 4.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(params.get("length_m", 1.0), "length_m", positive=True)
    angle_deg = validate_finite(params.get("angle_deg", 30.0), "angle_deg", positive=True)
    if angle_deg >= 90.0:
        raise ValueError("angle_deg must be < 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    theta0 = math.radians(angle_deg)
    r = length * math.sin(theta0)
    omega = math.sqrt(g / (length * math.cos(theta0)))
    v_tan = r * omega
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(r, 0.0),
        v0=(0.0, v_tan),
        accel_fn=lambda q: (-(omega * omega) * q[0], -(omega * omega) * q[1]),
        q_names=("x_m", "y_m"),
        v_names=("vx_mps", "vy_mps"),
        energy_fn=lambda q, v: 0.5 * (v[0] * v[0] + v[1] * v[1]) + 0.5 * omega * omega * (q[0] * q[0] + q[1] * q[1]),
        sample_count=sample_count,
    )


def _sim_charged_selector(duration_s: float = 1.0e-6, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_field = validate_finite(params.get("e_field_v_per_m", 1.0e4), "e_field_v_per_m")
    b_field = validate_finite(params.get("b_field_t", 0.2), "b_field_t", positive=True)
    q_over_m = validate_finite(params.get("q_over_m", 9.5788e7), "q_over_m")
    if q_over_m == 0.0:
        raise ValueError("q_over_m must be non-zero")
    vx0 = validate_finite(params.get("vx0_mps", e_field / b_field), "vx0_mps")
    vy0 = validate_finite(params.get("vy0_mps", 0.0), "vy0_mps")

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        x, y, vx, vy = s
        del x, y
        # E along +y, B along +z => F_x = q*vy*B, F_y = q*(E - vx*B)
        ax = q_over_m * vy * b_field
        ay = q_over_m * (e_field - vx * b_field)
        return (vx, vy, ax, ay)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, vx0, vy0),
        rhs=rhs,
        state_names=("x_m", "y_m", "vx_mps", "vy_mps"),
        invariant_fn=lambda _t, s: 0.5 * (s[2] * s[2] + s[3] * s[3]) - q_over_m * e_field * s[1],
        sample_count=sample_count,
    )


def _sim_three_mass_chain(duration_s: float = 10.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    k = validate_finite(params.get("spring_k", 10.0), "spring_k", positive=True)
    m = validate_finite(params.get("mass_kg", 1.0), "mass_kg", positive=True)
    x1_0 = validate_finite(params.get("x1_0", 0.5), "x1_0")
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(x1_0, 0.0, 0.0),
        v0=(0.0, 0.0, 0.0),
        accel_fn=lambda q: (
            (-2.0 * k * q[0] + k * q[1]) / m,
            (k * q[0] - 2.0 * k * q[1] + k * q[2]) / m,
            (k * q[1] - 2.0 * k * q[2]) / m,
        ),
        q_names=("x1_m", "x2_m", "x3_m"),
        v_names=("v1_mps", "v2_mps", "v3_mps"),
        energy_fn=lambda q, v: (
            0.5 * m * sum(vi * vi for vi in v)
            + 0.5 * k * (q[0] ** 2 + (q[1] - q[0]) ** 2 + (q[2] - q[1]) ** 2 + q[2] ** 2)
        ),
        sample_count=sample_count,
    )


def _sim_arrhenius_ramp(duration_s: float = 100.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    a_pre = validate_finite(params.get("pre_exponential", 1.0e8), "pre_exponential", positive=True)
    ea = validate_finite(params.get("activation_energy_j_per_mol", 65000.0), "activation_energy_j_per_mol", positive=True)
    t0 = validate_finite(params.get("t0_k", 290.0), "t0_k", positive=True)
    ramp = validate_finite(params.get("ramp_k_per_s", 0.8), "ramp_k_per_s", nonnegative=True)

    def rhs(t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        conc, prod = s
        temp = t0 + ramp * t
        rate = a_pre * math.exp(-ea / (8.314462618 * temp)) * conc
        return (-rate, rate)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(1.0, 0.0),
        rhs=rhs,
        state_names=("reactant", "product"),
        invariant_fn=lambda _t, s: s[0] + s[1],
        sample_count=sample_count,
    )


def _sim_adiabatic_expansion(duration_s: float = 1.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v0 = validate_finite(params.get("v0_m3", 1.0e-3), "v0_m3", positive=True)
    v_dot = validate_finite(params.get("expansion_rate_m3_per_s", 1.0e-3), "expansion_rate_m3_per_s", positive=True)
    p0 = validate_finite(params.get("p0_pa", 1.0e5), "p0_pa", positive=True)
    gamma = validate_finite(params.get("gamma", 1.4), "gamma", positive=True)
    if gamma <= 1.0:
        raise ValueError("gamma must be > 1.0")
    pv_gamma0 = p0 * (v0**gamma)

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        vol, pres, work = s
        dp = -gamma * pres * v_dot / vol
        dw = pres * v_dot
        return (v_dot, dp, dw)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(v0, p0, 0.0),
        rhs=rhs,
        state_names=("volume_m3", "pressure_pa", "work_j"),
        invariant_fn=lambda _t, s: s[1] * (s[0] ** gamma) - pv_gamma0,
        sample_count=sample_count,
    )


def _sim_mutation_selection(duration_s: float = 200.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    mu = validate_finite(params.get("mutation_rate", 1.0e-4), "mutation_rate", nonnegative=True)
    s_coeff = validate_finite(params.get("selection_coeff", 0.1), "selection_coeff", positive=True)
    q0 = validate_finite(params.get("q0", 0.1), "q0", nonnegative=True)
    if q0 > 1.0:
        raise ValueError("q0 must be <= 1.0")

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        q = st[0]
        dq = mu * (1.0 - q) - s_coeff * q * q * (1.0 - q)
        return (dq,)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(q0,),
        rhs=rhs,
        state_names=("allele_freq",),
        sample_count=sample_count,
    )


def _sim_seismic_ray(duration_s: float = 5.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v0 = validate_finite(params.get("v0_mps", 3000.0), "v0_mps", positive=True)
    grad = validate_finite(params.get("velocity_gradient_per_s", 0.5), "velocity_gradient_per_s", positive=True)
    angle_deg = validate_finite(params.get("takeoff_angle_deg", 30.0), "takeoff_angle_deg", positive=True)
    if angle_deg >= 90.0:
        raise ValueError("takeoff_angle_deg must be < 90")
    theta0 = math.radians(angle_deg)
    ray_param = math.sin(theta0) / v0

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        _x, z, theta = st
        vel = v0 + grad * z
        return (vel * math.sin(theta), vel * math.cos(theta), grad * math.sin(theta))

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, theta0),
        rhs=rhs,
        state_names=("x_m", "z_m", "theta_rad"),
        invariant_fn=lambda _t, st: math.sin(st[2]) / (v0 + grad * st[1]) - ray_param,
        sample_count=sample_count,
    )


def _sim_banked_curve(duration_s: float = 10.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("radius_m", 50.0), "radius_m", positive=True)
    bank_deg = validate_finite(params.get("bank_deg", 20.0), "bank_deg", positive=True)
    if bank_deg >= 90.0:
        raise ValueError("bank_deg must be < 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    a_c = g * math.tan(math.radians(bank_deg))
    v_design = math.sqrt(a_c * r)
    k_eff = a_c / r

    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(r, 0.0),
        v0=(0.0, v_design),
        accel_fn=lambda q: (-k_eff * q[0], -k_eff * q[1]),
        q_names=("x_m", "y_m"),
        v_names=("vx_mps", "vy_mps"),
        energy_fn=lambda q, v: 0.5 * (v[0] * v[0] + v[1] * v[1]) + 0.5 * k_eff * (q[0] * q[0] + q[1] * q[1]),
        sample_count=sample_count,
    )


def _sim_two_body_collision(duration_s: float = 2.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    m1 = validate_finite(params.get("m1_kg", 2.0), "m1_kg", positive=True)
    m2 = validate_finite(params.get("m2_kg", 3.0), "m2_kg", positive=True)
    x1 = validate_finite(params.get("x1_0_m", -2.0), "x1_0_m")
    x2 = validate_finite(params.get("x2_0_m", 2.0), "x2_0_m")
    v1 = validate_finite(params.get("v1_0_mps", 5.0), "v1_0_mps")
    v2 = validate_finite(params.get("v2_0_mps", 0.0), "v2_0_mps")
    e = validate_finite(params.get("restitution", 1.0), "restitution", nonnegative=True)
    if e > 1.0:
        raise ValueError("restitution must be <= 1.0")
    if x1 >= x2:
        raise ValueError("x1_0_m must be < x2_0_m")

    dt = t_end / n_steps
    p0 = m1 * v1 + m2 * v2
    ke0 = 0.5 * m1 * v1 * v1 + 0.5 * m2 * v2 * v2
    max_p_err = 0.0
    collided = False

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "x1_m": x1, "x2_m": x2, "v1_mps": v1, "v2_mps": v2})

    for step in range(1, n_steps + 1):
        x1 += v1 * dt
        x2 += v2 * dt
        if x1 >= x2 and v1 > v2:
            u1, u2 = v1, v2
            v1 = (m1 * u1 + m2 * u2 - m2 * e * (u1 - u2)) / (m1 + m2)
            v2 = (m1 * u1 + m2 * u2 + m1 * e * (u1 - u2)) / (m1 + m2)
            mid = 0.5 * (x1 + x2)
            x1 = mid - 1e-12
            x2 = mid + 1e-12
            collided = True
        max_p_err = max(max_p_err, abs((m1 * v1 + m2 * v2) - p0))
        if step in sample_idx:
            samples.append({"time_s": step * dt, "x1_m": x1, "x2_m": x2, "v1_mps": v1, "v2_mps": v2})

    ke_end = 0.5 * m1 * v1 * v1 + 0.5 * m2 * v2 * v2
    return {
        "x1_m": x1,
        "x2_m": x2,
        "v1_mps": v1,
        "v2_mps": v2,
        "collided": collided,
        "ke_loss_j": ke0 - ke_end,
        "max_momentum_error": max_p_err,
        "samples": samples,
    }


def _sim_planetary_escape(duration_s: float = 2000.0, steps: int = 2000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    mu_grav = validate_finite(params.get("gm_m3_per_s2", 3.986004418e14), "gm_m3_per_s2", positive=True)
    r0 = validate_finite(params.get("r0_m", 6.371e6), "r0_m", positive=True)
    v_r0 = validate_finite(params.get("vr0_mps", 12000.0), "vr0_mps", nonnegative=True)
    v_t0 = validate_finite(params.get("vt0_mps", 0.0), "vt0_mps", nonnegative=True)

    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(r0, 0.0),
        v0=(v_r0, v_t0),
        accel_fn=lambda q: (
            -mu_grav * q[0] / (math.hypot(q[0], q[1]) ** 3),
            -mu_grav * q[1] / (math.hypot(q[0], q[1]) ** 3),
        ),
        q_names=("x_m", "y_m"),
        v_names=("vx_mps", "vy_mps"),
        energy_fn=lambda q, v: 0.5 * (v[0] * v[0] + v[1] * v[1]) - mu_grav / math.hypot(q[0], q[1]),
        sample_count=sample_count,
    )


def _sim_wheatstone_transient(duration_s: float = 0.05, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r1 = validate_finite(params.get("r1_ohm", 100.0), "r1_ohm", positive=True)
    r2 = validate_finite(params.get("r2_ohm", 200.0), "r2_ohm", positive=True)
    r3 = validate_finite(params.get("r3_ohm", 150.0), "r3_ohm", positive=True)
    r4 = validate_finite(params.get("r4_ohm", 300.0), "r4_ohm", positive=True)
    v_sup = validate_finite(params.get("v_supply_v", 10.0), "v_supply_v")
    l_g = validate_finite(params.get("galvanometer_l_h", 0.05), "galvanometer_l_h", positive=True)
    r_g = validate_finite(params.get("galvanometer_r_ohm", 50.0), "galvanometer_r_ohm", positive=True)

    r_th = (r1 * r2) / (r1 + r2) + (r3 * r4) / (r3 + r4) + r_g
    v_th = v_sup * (r2 / (r1 + r2) - r4 / (r3 + r4))

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0,),
        rhs=lambda _t, st: ((v_th - r_th * st[0]) / l_g,),
        state_names=("bridge_current_a",),
        sample_count=sample_count,
    )


def _sim_compton_sweep(duration_s: float = 180.0, steps: int = 180, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_deg = validate_finite(duration_s, "duration_s", positive=True)
    if max_deg > 180.0:
        raise ValueError("duration_s (max angle deg) must be <= 180")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam = validate_finite(params.get("wavelength_m", 1.0e-10), "wavelength_m", positive=True)

    h_p = 6.62607015e-34
    m_e = 9.1093837015e-31
    c_l = 299792458.0
    lam_c = h_p / (m_e * c_l)
    e_in = (h_p * c_l) / lam

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_e_err = 0.0
    lam_out = lam
    k_recoil = 0.0
    for step in range(n_steps + 1):
        ang = (max_deg * step) / n_steps
        lam_out = lam + lam_c * (1.0 - math.cos(math.radians(ang)))
        e_out = (h_p * c_l) / lam_out
        k_recoil = e_in - e_out
        max_e_err = max(max_e_err, abs((e_out + k_recoil) - e_in))
        if step in sample_idx:
            samples.append(
                {
                    "angle_deg": ang,
                    "scattered_wavelength_m": lam_out,
                    "recoil_electron_energy_j": k_recoil,
                }
            )

    return {
        "scattered_wavelength_m": lam_out,
        "recoil_electron_energy_j": k_recoil,
        "max_energy_error": max_e_err,
        "samples": samples,
    }


def _sim_bohr_cascade(duration_s: float = 5.0e-8, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    a32 = validate_finite(params.get("a32_per_s", 4.4e7), "a32_per_s", positive=True)
    a31 = validate_finite(params.get("a31_per_s", 5.6e7), "a31_per_s", nonnegative=True)
    a21 = validate_finite(params.get("a21_per_s", 4.7e8), "a21_per_s", positive=True)

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        p3, p2, _p1 = st
        dp3 = -(a32 + a31) * p3
        dp2 = a32 * p3 - a21 * p2
        dp1 = a31 * p3 + a21 * p2
        return (dp3, dp2, dp1)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(1.0, 0.0, 0.0),
        rhs=rhs,
        state_names=("p_n3", "p_n2", "p_n1"),
        invariant_fn=lambda _t, st: st[0] + st[1] + st[2],
        sample_count=sample_count,
    )


def _sim_otto_cycle(duration_s: float = 4.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    del duration_s
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    v_max = validate_finite(params.get("v_max_m3", 1.0e-3), "v_max_m3", positive=True)
    r_comp = validate_finite(params.get("compression_ratio", 8.0), "compression_ratio", positive=True)
    if r_comp <= 1.0:
        raise ValueError("compression_ratio must be > 1.0")
    t1 = validate_finite(params.get("t1_k", 300.0), "t1_k", positive=True)
    q_in = validate_finite(params.get("q_in_j", 1000.0), "q_in_j", positive=True)
    gamma = validate_finite(params.get("gamma", 1.4), "gamma", positive=True)
    if gamma <= 1.0:
        raise ValueError("gamma must be > 1.0")
    n_mol = validate_finite(params.get("moles", 0.04), "moles", positive=True)

    r_gas = 8.314462618
    c_v = n_mol * r_gas / (gamma - 1.0)
    v_min = v_max / r_comp

    # 1->2 adiabatic compression (v_max -> v_min)
    sub = max(1, n_steps // 2)
    dv_comp = (v_min - v_max) / sub
    w_comp = 0.0
    v_cur = v_max
    t_cur = t1
    p_cur = (n_mol * r_gas * t_cur) / v_cur
    pv_g_12 = p_cur * (v_cur**gamma)
    for k in range(1, sub + 1):
        v_next = v_max + k * dv_comp
        p_next = pv_g_12 / (v_next**gamma)
        w_comp += 0.5 * (p_cur + p_next) * dv_comp
        v_cur, p_cur = v_next, p_next
    t2 = t1 * (r_comp ** (gamma - 1.0))

    # 2->3 isochoric heating at v_min
    t3 = t2 + q_in / c_v
    p3 = (n_mol * r_gas * t3) / v_min

    # 3->4 adiabatic expansion (v_min -> v_max)
    dv_exp = (v_max - v_min) / sub
    w_exp = 0.0
    v_cur = v_min
    p_cur = p3
    pv_g_34 = p_cur * (v_cur**gamma)
    for k in range(1, sub + 1):
        v_next = v_min + k * dv_exp
        p_next = pv_g_34 / (v_next**gamma)
        w_exp += 0.5 * (p_cur + p_next) * dv_exp
        v_cur, p_cur = v_next, p_next
    t4 = t3 * (r_comp ** (1.0 - gamma))
    q_out = c_v * (t4 - t1)

    w_net = w_comp + w_exp
    efficiency = w_net / q_in
    cycle_states = [
        {"stage": 1.0, "volume_m3": v_max, "temp_k": t1},
        {"stage": 2.0, "volume_m3": v_min, "temp_k": t2},
        {"stage": 3.0, "volume_m3": v_min, "temp_k": t3},
        {"stage": 4.0, "volume_m3": v_max, "temp_k": t4},
    ]
    samples = [cycle_states[min(3, round(i * 3 / max(1, n_samples - 1)))] for i in range(n_samples)] if n_samples > 0 else []

    return {
        "net_work_j": w_net,
        "thermal_efficiency": efficiency,
        "q_out_j": q_out,
        "cycle_energy_balance_error_j": abs((q_in - q_out) - w_net),
        "samples": samples,
    }


def verify_step_halving_convergence(
    system_id: str,
    target_key: str,
    *,
    base_steps: int = 200,
    duration_s: float = 1.0,
    **params: Any,
) -> dict[str, float]:
    """Measure numerical convergence order via step-halving (N, 2N, 4N)."""
    n0 = validate_positive_int(base_steps, "base_steps")
    y1 = float(simulate_exam_system(system_id, duration_s=duration_s, steps=n0, **params)[target_key])
    y2 = float(simulate_exam_system(system_id, duration_s=duration_s, steps=2 * n0, **params)[target_key])
    y4 = float(simulate_exam_system(system_id, duration_s=duration_s, steps=4 * n0, **params)[target_key])
    err_coarse = abs(y1 - y4)
    err_fine = abs(y2 - y4)
    ratio = err_coarse / err_fine if err_fine > 0.0 else float("inf")
    return {"err_coarse": err_coarse, "err_fine": err_fine, "error_ratio": ratio}


def _sim_helical_cyclotron(duration_s: float = 2.0e-7, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    q_over_m = validate_finite(params.get("q_over_m", 9.5788e7), "q_over_m")
    if q_over_m == 0.0:
        raise ValueError("q_over_m must be non-zero")
    b_field = validate_finite(params.get("b_field_t", 0.5), "b_field_t", positive=True)
    vp = validate_finite(params.get("v_perp_mps", 1.0e5), "v_perp_mps", nonnegative=True)
    vz = validate_finite(params.get("v_parallel_mps", 5.0e4), "v_parallel_mps")
    omega_c = q_over_m * b_field

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0, vp, 0.0, vz),
        rhs=lambda _t, s: (s[3], s[4], s[5], omega_c * s[4], -omega_c * s[3], 0.0),
        state_names=("x_m", "y_m", "z_m", "vx_mps", "vy_mps", "vz_mps"),
        invariant_fn=lambda _t, s: 0.5 * (s[3] * s[3] + s[4] * s[4] + s[5] * s[5]),
        sample_count=sample_count,
    )


def _sim_malus_sweep(duration_s: float = 90.0, steps: int = 180, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_deg = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    i0 = validate_finite(params.get("incident_intensity", 100.0), "incident_intensity", nonnegative=True)
    n_pol = validate_positive_int(params.get("num_polarizers", 3), "num_polarizers")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    final_i = 0.0
    max_err = 0.0
    for step in range(n_steps + 1):
        ang = (max_deg * step) / n_steps
        cos_sq = math.cos(math.radians(ang)) ** 2
        trans = 0.5 * i0 * (cos_sq ** (n_pol - 1))
        max_err = max(max_err, max(0.0, trans - 0.5 * i0))
        final_i = trans
        if step in sample_idx:
            samples.append({"step_angle_deg": ang, "transmitted_intensity": trans})

    return {"transmitted_intensity": final_i, "max_bound_error": max_err, "samples": samples}


def _sim_faraday_electrolysis(duration_s: float = 964.8533212, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    i_base = validate_finite(params.get("current_a", 2.0), "current_a", nonnegative=True)
    i_amp = validate_finite(params.get("ripple_a", 0.5), "ripple_a", nonnegative=True)
    omega = validate_finite(params.get("ripple_omega_rad_s", 0.05), "ripple_omega_rad_s", nonnegative=True)
    mm = validate_finite(params.get("molar_mass_g_per_mol", 63.546), "molar_mass_g_per_mol", positive=True)
    z = validate_positive_int(params.get("valence", 2), "valence")
    faraday = 96485.33212

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0),
        rhs=lambda t, _s: (
            i_base + i_amp * math.sin(omega * t),
            ((i_base + i_amp * math.sin(omega * t)) / (faraday * z)) * mm,
        ),
        state_names=("charge_c", "deposited_mass_g"),
        invariant_fn=lambda _t, s: s[1] - (s[0] / (faraday * z)) * mm,
        sample_count=sample_count,
    )


def _sim_clausius_heating(duration_s: float = 50.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t1 = validate_finite(params.get("t1_k", 300.0), "t1_k", positive=True)
    p1 = validate_finite(params.get("p1_pa", 3536.0), "p1_pa", positive=True)
    dh = validate_finite(params.get("delta_h_vap_j_per_mol", 40650.0), "delta_h_vap_j_per_mol", positive=True)
    ramp = validate_finite(params.get("ramp_k_per_s", 1.5), "ramp_k_per_s", nonnegative=True)
    r_gas = 8.314462618

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        temp, pres = s
        dp_dt = pres * (dh / (r_gas * temp * temp)) * ramp
        return (ramp, dp_dt)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(t1, p1),
        rhs=rhs,
        state_names=("temperature_k", "vapor_pressure_pa"),
        invariant_fn=lambda _t, s: math.log(s[1] / p1) + (dh / r_gas) * (1.0 / s[0] - 1.0 / t1),
        sample_count=sample_count,
    )


def _sim_dna_melting(duration_s: float = 60.0, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    t_start = validate_finite(params.get("t_start_k", 310.0), "t_start_k", positive=True)
    dh = validate_finite(params.get("delta_h_j_per_mol", -280000.0), "delta_h_j_per_mol")
    ds = validate_finite(params.get("delta_s_j_per_mol_k", -800.0), "delta_s_j_per_mol_k")
    if dh >= 0.0 or ds >= 0.0:
        raise ValueError("delta_h_j_per_mol and delta_s_j_per_mol_k must be < 0")
    r_gas = 8.314462618

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    f_ds = 1.0
    temp = t_start
    for step in range(n_steps + 1):
        temp = t_start + (t_span * step) / n_steps
        k_eq = math.exp(-(dh - temp * ds) / (r_gas * temp))
        f_ds = k_eq / (1.0 + k_eq)
        f_ss = 1.0 - f_ds
        max_err = max(max_err, abs((f_ds + f_ss) - 1.0))
        if step in sample_idx:
            samples.append({"temperature_k": temp, "ds_fraction": f_ds, "ss_fraction": f_ss})

    return {
        "temperature_k": temp,
        "melting_temp_k": dh / ds,
        "ds_fraction": f_ds,
        "max_fraction_error": max_err,
        "samples": samples,
    }


def _sim_moist_foehn(duration_s: float = 6000.0, steps: int = 600, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    path_len = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    t0 = validate_finite(params.get("initial_temp_c", 20.0), "initial_temp_c")
    h_lcl = validate_finite(params.get("lcl_height_m", 1000.0), "lcl_height_m", nonnegative=True)
    h_ridge = validate_finite(params.get("ridge_height_m", 3000.0), "ridge_height_m", positive=True)
    gd = validate_finite(params.get("dry_lapse_c_per_m", 0.0098), "dry_lapse_c_per_m", positive=True)
    gm = validate_finite(params.get("moist_lapse_c_per_m", 0.006), "moist_lapse_c_per_m", positive=True)
    if h_lcl > h_ridge:
        raise ValueError("lcl_height_m must be <= ridge_height_m")
    if gm >= gd:
        raise ValueError("moist_lapse_c_per_m must be < dry_lapse_c_per_m")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    temp = t0
    alt = 0.0
    ds = path_len / n_steps
    for step in range(n_steps + 1):
        s = step * ds
        if s <= 0.5 * path_len:
            alt = h_ridge * (s / (0.5 * path_len))
            if alt <= h_lcl:
                temp = t0 - gd * alt
            else:
                temp = (t0 - gd * h_lcl) - gm * (alt - h_lcl)
        else:
            alt = h_ridge * (1.0 - (s - 0.5 * path_len) / (0.5 * path_len))
            t_ridge = (t0 - gd * h_lcl) - gm * (h_ridge - h_lcl)
            temp = t_ridge + gd * (h_ridge - alt)
        if step in sample_idx:
            samples.append({"distance_m": s, "altitude_m": alt, "temp_c": temp})

    return {
        "leeward_temp_c": temp,
        "foehn_warming_c": temp - t0,
        "samples": samples,
    }


def _sim_ac_rlc_resonance(duration_s: float = 0.1, steps: int = 2000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("resistance_ohm", 10.0), "resistance_ohm", positive=True)
    l_val = validate_finite(params.get("inductance_h", 0.05), "inductance_h", positive=True)
    c_val = validate_finite(params.get("capacitance_f", 2.0e-5), "capacitance_f", positive=True)
    omega = validate_finite(params.get("drive_omega_rad_s", 1000.0), "drive_omega_rad_s", positive=True)
    v_peak = validate_finite(params.get("v_peak_v", 100.0), "v_peak_v", nonnegative=True)

    def rhs(t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        q, curr, e_in, e_diss = s
        v_src = v_peak * math.sin(omega * t)
        di = (v_src - r * curr - q / c_val) / l_val
        return (curr, di, v_src * curr, r * curr * curr)

    def energy_bal(_t: float, s: tuple[float, ...]) -> float:
        q, curr, e_in, e_diss = s
        e_stored = 0.5 * l_val * curr * curr + 0.5 * (q * q) / c_val
        return e_stored + e_diss - e_in

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0, 0.0),
        rhs=rhs,
        state_names=("charge_c", "current_a", "energy_input_j", "energy_dissipated_j"),
        invariant_fn=energy_bal,
        sample_count=sample_count,
    )


def _sim_relativistic_force(duration_s: float = 1.0e7, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    f = validate_finite(params.get("force_n", 1.0e-22), "force_n")
    m = validate_finite(params.get("mass_kg", 1.6726e-27), "mass_kg", positive=True)
    c_l = 299792458.0
    mc = m * c_l
    rest_e_sq = (mc * c_l) ** 2

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        _x, p = s
        vel = p / (m * math.hypot(1.0, p / mc))
        return (vel, f)

    def inv(_t: float, s: tuple[float, ...]) -> float:
        _x, p = s
        e_tot = math.hypot(mc * c_l, p * c_l)
        return (e_tot * e_tot - (p * c_l) ** 2) / rest_e_sq

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0),
        rhs=rhs,
        state_names=("x_m", "momentum_kg_mps"),
        invariant_fn=inv,
        sample_count=sample_count,
    )


def _sim_ostwald_dilution(duration_s: float = 10.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_add = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    c0 = validate_finite(params.get("c0_mol_l", 0.1), "c0_mol_l", positive=True)
    v0 = validate_finite(params.get("v0_l", 1.0), "v0_l", positive=True)
    ka = validate_finite(params.get("ka", 1.8e-5), "ka", positive=True)

    moles0 = c0 * v0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    alpha = 0.0
    c_cur = c0
    for step in range(n_steps + 1):
        vol = v0 + (v_add * step) / n_steps
        c_cur = moles0 / vol
        alpha = (-ka + math.sqrt(ka * ka + 4.0 * ka * c_cur)) / (2.0 * c_cur)
        max_err = max(max_err, abs(c_cur * vol - moles0))
        if step in sample_idx:
            samples.append({"volume_l": vol, "concentration_mol_l": c_cur, "ionization_degree": alpha})

    return {
        "final_concentration_mol_l": c_cur,
        "ionization_degree": alpha,
        "max_solute_moles_error": max_err,
        "samples": samples,
    }


def _sim_repressilator(duration_s: float = 40.0, steps: int = 2000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    alpha = validate_finite(params.get("alpha_transcription", 20.0), "alpha_transcription", positive=True)
    alpha0 = validate_finite(params.get("alpha0_leak", 0.01), "alpha0_leak", nonnegative=True)
    beta = validate_finite(params.get("beta_translation", 5.0), "beta_translation", positive=True)
    hill_n = validate_finite(params.get("hill_n", 2.5), "hill_n", positive=True)

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        m1, m2, m3, p1, p2, p3 = s
        dm1 = -m1 + alpha / (1.0 + max(0.0, p3) ** hill_n) + alpha0
        dm2 = -m2 + alpha / (1.0 + max(0.0, p1) ** hill_n) + alpha0
        dm3 = -m3 + alpha / (1.0 + max(0.0, p2) ** hill_n) + alpha0
        dp1 = -beta * (p1 - m1)
        dp2 = -beta * (p2 - m2)
        dp3 = -beta * (p3 - m3)
        return (dm1, dm2, dm3, dp1, dp2, dp3)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(1.0, 0.2, 0.5, 2.0, 0.5, 0.8),
        rhs=rhs,
        state_names=("m1", "m2", "m3", "p1", "p2", "p3"),
        sample_count=sample_count,
    )


def _sim_ghk_relaxation(duration_s: float = 0.02, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v0 = validate_finite(params.get("v0_v", -0.02), "v0_v")
    tau = validate_finite(params.get("tau_s", 0.002), "tau_s", positive=True)
    temp = validate_finite(params.get("temperature_k", 310.15), "temperature_k", positive=True)
    p_k = validate_finite(params.get("p_k", 1.0), "p_k", nonnegative=True)
    p_na = validate_finite(params.get("p_na", 0.04), "p_na", nonnegative=True)
    p_cl = validate_finite(params.get("p_cl", 0.45), "p_cl", nonnegative=True)

    num = p_k * 5.0 + p_na * 145.0 + p_cl * 10.0
    den = p_k * 140.0 + p_na * 15.0 + p_cl * 110.0
    v_ghk = (8.314462618 * temp / 96485.33212) * math.log(num / den)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(v0,),
        rhs=lambda _t, s: ((v_ghk - s[0]) / tau,),
        state_names=("membrane_potential_v",),
        invariant_fn=lambda t, s: s[0] - (v_ghk + (v0 - v_ghk) * math.exp(-t / tau)),
        sample_count=sample_count,
    )


def _sim_friedmann_cosmos(duration_s: float = 1.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    h0 = validate_finite(params.get("h0_per_gyr", 0.0715), "h0_per_gyr", positive=True)
    om = validate_finite(params.get("omega_m", 0.3), "omega_m", nonnegative=True)
    if om > 1.0:
        raise ValueError("omega_m must be <= 1.0")
    ol = 1.0 - om
    a0 = validate_finite(params.get("a0", 0.5), "a0", positive=True)

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        a = s[0]
        da = h0 * a * math.sqrt(om / (a * a * a) + ol)
        return (da,)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(a0,),
        rhs=rhs,
        state_names=("scale_factor",),
        sample_count=sample_count,
    )


def _sim_rigid_rolling(duration_s: float = 1.5, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    ang = validate_finite(params.get("incline_deg", 30.0), "incline_deg", positive=True)
    if ang >= 90.0:
        raise ValueError("incline_deg must be < 90")
    beta = validate_finite(params.get("inertia_beta", 0.5), "inertia_beta", nonnegative=True)
    mass = validate_finite(params.get("mass_kg", 1.0), "mass_kg", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    sin_th = math.sin(math.radians(ang))
    acc = (g * sin_th) / (1.0 + beta)

    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(0.0,),
        v0=(0.0,),
        accel_fn=lambda _q: (acc,),
        q_names=("distance_m",),
        v_names=("speed_mps",),
        energy_fn=lambda q, v: 0.5 * mass * (1.0 + beta) * v[0] * v[0] - mass * g * sin_th * q[0],
        sample_count=sample_count,
    )


def _sim_thin_film_sweep(duration_s: float = 4.0e-7, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam_min = validate_finite(params.get("wavelength_min_m", 3.8e-7), "wavelength_min_m", positive=True)
    n_idx = validate_finite(params.get("refractive_index", 1.38), "refractive_index", positive=True)
    thick = validate_finite(params.get("thickness_m", 1.0e-7), "thickness_m", positive=True)

    opd = 2.0 * n_idx * thick
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    refl = 0.0
    lam = lam_min
    for step in range(n_steps + 1):
        lam = lam_min + (span * step) / n_steps
        phase = (2.0 * math.pi * opd) / lam
        refl = math.sin(0.5 * phase) ** 2
        trans = 1.0 - refl
        max_err = max(max_err, abs((refl + trans) - 1.0))
        if step in sample_idx:
            samples.append({"wavelength_m": lam, "reflectance": refl, "transmittance": trans})

    return {
        "final_wavelength_m": lam,
        "reflectance": refl,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_solubility_kinetics(duration_s: float = 50.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    k_precip = validate_finite(params.get("k_precip", 10.0), "k_precip", positive=True)
    ksp = validate_finite(params.get("ksp", 1.8e-10), "ksp", positive=True)
    c_comm = validate_finite(params.get("common_ion_mol_l", 0.01), "common_ion_mol_l", nonnegative=True)
    s0 = validate_finite(params.get("s0_mol_l", 1.0e-4), "s0_mol_l", positive=True)

    message = "RK4 produced a negative dissolved concentration; increase steps"

    def rhs(_t: float, st: tuple[float, ...]) -> tuple[float, ...]:
        s_cur = st[0]
        if s_cur < 0.0:
            raise ValueError(message)
        ion_prod = s_cur * (s_cur + c_comm)
        return (-k_precip * (ion_prod - ksp),)

    result = run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(s0,),
        rhs=rhs,
        state_names=("dissolved_mol_l",),
        sample_count=sample_count,
    )
    # The accepted final state is not passed back into rhs when the run ends.
    if result["dissolved_mol_l"] < 0.0:
        raise ValueError(message)
    return result



def _sim_mwc_titration(duration_s: float = 10.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_alpha = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    l_const = validate_finite(params.get("allosteric_l", 100.0), "allosteric_l", positive=True)
    c = validate_finite(params.get("affinity_ratio_c", 0.01), "affinity_ratio_c", nonnegative=True)
    if c > 1.0:
        raise ValueError("affinity_ratio_c must be <= 1.0")
    n = validate_positive_int(params.get("subunits_n", 4), "subunits_n")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    y_sat = 0.0
    r_frac = 0.0
    for step in range(n_steps + 1):
        alpha = (max_alpha * step) / n_steps
        r_term = (1.0 + alpha) ** n
        t_term = l_const * ((1.0 + c * alpha) ** n)
        den = r_term + t_term
        r_frac = r_term / den
        t_frac = t_term / den
        num = l_const * c * alpha * ((1.0 + c * alpha) ** (n - 1)) + alpha * ((1.0 + alpha) ** (n - 1))
        y_sat = num / den
        max_err = max(max_err, abs((r_frac + t_frac) - 1.0))
        if step in sample_idx:
            samples.append({"ligand_alpha": alpha, "saturation_y": y_sat, "r_state_fraction": r_frac})

    return {
        "saturation_y": y_sat,
        "r_state_fraction": r_frac,
        "max_state_conservation_error": max_err,
        "samples": samples,
    }


def _sim_ross_macdonald(duration_s: float = 200.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("vector_host_ratio_m", 2.0), "vector_host_ratio_m", positive=True)
    a = validate_finite(params.get("biting_rate_a", 0.3), "biting_rate_a", positive=True)
    b = validate_finite(params.get("b_v_to_h", 0.4), "b_v_to_h", positive=True)
    c = validate_finite(params.get("c_h_to_v", 0.4), "c_h_to_v", positive=True)
    r = validate_finite(params.get("recovery_r", 0.05), "recovery_r", positive=True)
    mu = validate_finite(params.get("vector_mortality_mu", 0.1), "vector_mortality_mu", positive=True)
    ih0 = validate_finite(params.get("ih0", 0.05), "ih0", nonnegative=True)
    iv0 = validate_finite(params.get("iv0", 0.01), "iv0", nonnegative=True)
    if ih0 > 1.0 or iv0 > 1.0:
        raise ValueError("initial infected fractions must be <= 1.0")

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        ih, iv = s
        dih = m * a * b * iv * (1.0 - ih) - r * ih
        div = a * c * ih * (1.0 - iv) - mu * iv
        return (dih, div)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(ih0, iv0),
        rhs=rhs,
        state_names=("host_infected", "vector_infected"),
        sample_count=sample_count,
    )


def _sim_two_layer_greenhouse(duration_s: float = 200.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    f_sol = validate_finite(params.get("absorbed_solar_w_m2", 240.0), "absorbed_solar_w_m2", positive=True)
    eps = validate_finite(params.get("emissivity", 0.85), "emissivity", positive=True)
    if eps > 1.0:
        raise ValueError("emissivity must be <= 1.0")
    cs = validate_finite(params.get("c_surface", 10.0), "c_surface", positive=True)
    ca = validate_finite(params.get("c_atm", 2.0), "c_atm", positive=True)
    sigma = 5.670374419e-8

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        ts, t1, t2 = s
        fs = sigma * (ts**4)
        f1 = sigma * (t1**4)
        f2 = sigma * (t2**4)
        dts = (f_sol + eps * f1 + eps * (1.0 - eps) * f2 - fs) / cs
        dt1 = (eps * fs + eps * eps * f2 - 2.0 * eps * f1) / ca
        dt2 = (eps * (1.0 - eps) * fs + eps * eps * f1 - 2.0 * eps * f2) / ca
        return (dts, dt1, dt2)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(280.0, 250.0, 220.0),
        rhs=rhs,
        state_names=("surface_temp_k", "lower_atm_temp_k", "upper_atm_temp_k"),
        sample_count=sample_count,
    )


def _sim_infinite_well_sweep(duration_s: float = 1.0e-9, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_q = validate_positive_int(params.get("quantum_n", 2), "quantum_n")

    dx = length / n_steps
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    integral_prob = 0.0
    prev_p = 0.0
    for step in range(n_steps + 1):
        x = step * dx
        psi = math.sqrt(2.0 / length) * math.sin((n_q * math.pi * x) / length)
        prob = psi * psi
        if step > 0:
            integral_prob += 0.5 * (prev_p + prob) * dx
        prev_p = prob
        if step in sample_idx:
            samples.append({"x_m": x, "prob_density_per_m": prob, "cumulative_prob": integral_prob})

    return {
        "total_probability": integral_prob,
        "max_norm_error": abs(integral_prob - 1.0),
        "samples": samples,
    }


def _sim_rc_lowpass_transient(duration_s: float = 0.02, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("resistance_ohm", 1000.0), "resistance_ohm", positive=True)
    c = validate_finite(params.get("capacitance_f", 1.0e-6), "capacitance_f", positive=True)
    omega = validate_finite(params.get("omega_rad_s", 1000.0), "omega_rad_s", nonnegative=True)
    v_peak = validate_finite(params.get("v_peak_v", 5.0), "v_peak_v", nonnegative=True)
    tau = r * c

    def rhs(t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        vc, e_in, e_diss = s
        vin = v_peak * math.sin(omega * t)
        curr = (vin - vc) / r
        return (curr / c, vin * curr, r * curr * curr)

    def energy_bal(_t: float, s: tuple[float, ...]) -> float:
        vc, e_in, e_diss = s
        return 0.5 * c * vc * vc + e_diss - e_in

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0),
        rhs=rhs,
        state_names=("v_cap_v", "energy_input_j", "energy_dissipated_j"),
        invariant_fn=energy_bal,
        sample_count=sample_count,
    )


def _sim_buffer_perturbation(duration_s: float = 0.02, steps: int = 100, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_oh = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    c_tot = validate_finite(params.get("total_acid_mol_l", 0.1), "total_acid_mol_l", positive=True)
    c_base0 = validate_finite(params.get("initial_base_mol_l", 0.05), "initial_base_mol_l", nonnegative=True)
    ka = validate_finite(params.get("ka", 1.8e-5), "ka", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_res = 0.0
    ph_cur = 7.0
    for step in range(n_steps + 1):
        cb = c_base0 + (max_oh * step) / n_steps

        def _res(ph_val: float) -> float:
            h = 10.0 ** (-ph_val)
            return (h + cb) - (1.0e-14 / h + c_tot * ka / (h + ka))

        lo, hi = 0.0, 14.0
        for _ in range(70):
            mid = 0.5 * (lo + hi)
            if _res(mid) > 0.0:
                lo = mid
            else:
                hi = mid
        ph_cur = 0.5 * (lo + hi)
        max_res = max(max_res, abs(_res(ph_cur)))
        if step in sample_idx:
            samples.append({"added_base_mol_l": cb - c_base0, "ph": ph_cur})

    return {
        "final_ph": ph_cur,
        "max_charge_residual": max_res,
        "samples": samples,
    }


def _sim_neural_cable_diffusion(duration_s: float = 0.01, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_nodes = validate_positive_int(params.get("num_nodes", 41), "num_nodes")
    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")
    length_cm = validate_finite(params.get("length_cm", 0.5), "length_cm", positive=True)
    lam_cm = validate_finite(params.get("space_constant_cm", 0.158113883), "space_constant_cm", positive=True)
    tau_s = validate_finite(params.get("time_constant_s", 0.01), "time_constant_s", positive=True)
    v0_mv = validate_finite(params.get("v0_mv", 20.0), "v0_mv")

    dx = length_cm / (n_nodes - 1)
    dt = t_end / n_steps
    alpha = (lam_cm * lam_cm * dt) / (tau_s * dx * dx)
    decay = dt / tau_s
    if 2.0 * alpha + decay > 1.0:
        raise ValueError("explicit cable diffusion CFL violated")

    v = [0.0] * n_nodes
    v[0] = v0_mv
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "mid_voltage_mv": v[n_nodes // 2], "end_voltage_mv": v[-1]})

    for step in range(1, n_steps + 1):
        v_next = list(v)
        v_next[0] = v0_mv
        for i in range(1, n_nodes - 1):
            v_next[i] = v[i] + alpha * (v[i + 1] - 2.0 * v[i] + v[i - 1]) - decay * v[i]
        # Sealed end Neumann boundary at i = n_nodes - 1
        v_next[-1] = v[-1] + alpha * (2.0 * v[-2] - 2.0 * v[-1]) - decay * v[-1]
        v = v_next
        if step in sample_idx:
            samples.append({"time_s": step * dt, "mid_voltage_mv": v[n_nodes // 2], "end_voltage_mv": v[-1]})

    return {
        "mid_voltage_mv": v[n_nodes // 2],
        "end_voltage_mv": v[-1],
        "cfl_factor": 2.0 * alpha + decay,
        "samples": samples,
    }


def _sim_saturable_pk(duration_s: float = 4.0, steps: int = 800, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    c0 = validate_finite(params.get("c0_mg_l", 20.0), "c0_mg_l", positive=True)
    vmax = validate_finite(params.get("v_max_mg_l_h", 4.0), "v_max_mg_l_h", positive=True)
    km = validate_finite(params.get("km_mg_l", 5.0), "km_mg_l", positive=True)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(c0,),
        rhs=lambda _t, s: (-(vmax * max(0.0, s[0])) / (km + max(0.0, s[0])),),
        state_names=("conc_mg_l",),
        invariant_fn=lambda t, s: s[0] - c0 + km * math.log(max(s[0], 1e-30) / c0) + vmax * t,
        sample_count=sample_count,
    )


def _sim_ekman_spiral(duration_s: float = 120.0, steps: int = 600, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    z_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    tau0 = validate_finite(params.get("wind_stress_pa", 0.1), "wind_stress_pa", nonnegative=True)
    az = validate_finite(params.get("eddy_viscosity_m2_s", 0.02), "eddy_viscosity_m2_s", positive=True)
    lat = validate_finite(params.get("latitude_deg", 35.0), "latitude_deg")
    if abs(lat) > 90.0 or lat == 0.0:
        raise ValueError("latitude_deg must be non-zero in [-90, 90]")
    rho = validate_finite(params.get("water_density_kg_m3", 1025.0), "water_density_kg_m3", positive=True)

    f = 2.0 * 7.2921159e-5 * math.sin(math.radians(lat))
    d_e = math.pi * math.sqrt((2.0 * az) / abs(f))
    a_scale = math.pi / d_e
    v0 = tau0 / (rho * math.sqrt(az * abs(f)))
    sign_f = 1.0 if f > 0.0 else -1.0

    dz = z_max / n_steps
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    u_trans = 0.0
    v_trans = 0.0
    prev_u = 0.0
    prev_v = 0.0
    for step in range(n_steps + 1):
        z = step * dz
        decay = math.exp(-a_scale * z)
        ang = 0.25 * math.pi - a_scale * z
        # Wind along +y => surface current 45 deg to the right (+x, +y) in N. hemisphere
        u = sign_f * v0 * decay * math.cos(ang)
        v = v0 * decay * math.sin(ang)
        if step > 0:
            u_trans += 0.5 * (prev_u + u) * dz
            v_trans += 0.5 * (prev_v + v) * dz
        prev_u, prev_v = u, v
        if step in sample_idx:
            samples.append({"depth_m": z, "u_mps": u, "v_mps": v})

    mass_trans_x = rho * u_trans
    mass_trans_y = rho * v_trans
    return {
        "ekman_depth_m": d_e,
        "mass_transport_x_kg_m_s": mass_trans_x,
        "mass_transport_y_kg_m_s": mass_trans_y,
        "theoretical_mass_transport_kg_m_s": tau0 / f,
        "samples": samples,
    }


def _sim_planck_spectrum(duration_s: float = 9.9e-6, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    temp = validate_finite(params.get("temperature_k", 5778.0), "temperature_k", positive=True)
    lam_min = validate_finite(params.get("wavelength_min_m", 1.0e-7), "wavelength_min_m", positive=True)

    h_p = 6.62607015e-34
    c_l = 299792458.0
    k_b = 1.380649e-23
    sigma = 5.670374419e-8

    dlam = span / n_steps
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    integrated_exitance = 0.0
    prev_m = 0.0
    for step in range(n_steps + 1):
        lam = lam_min + step * dlam
        expo = (h_p * c_l) / (lam * k_b * temp)
        m_lam = 0.0 if expo > 700.0 else (2.0 * math.pi * h_p * c_l * c_l) / ((lam**5) * math.expm1(expo))
        if step > 0:
            integrated_exitance += 0.5 * (prev_m + m_lam) * dlam
        prev_m = m_lam
        if step in sample_idx:
            samples.append({"wavelength_m": lam, "spectral_exitance_w_m3": m_lam})

    sb_total = sigma * (temp**4)
    return {
        "integrated_exitance_w_m2": integrated_exitance,
        "stefan_boltzmann_w_m2": sb_total,
        "relative_band_fraction": integrated_exitance / sb_total,
        "samples": samples,
    }


def _sim_torricelli_drain(duration_s: float = 30.0, steps: int = 600, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    a_tank = validate_finite(params.get("tank_area_m2", 1.0), "tank_area_m2", positive=True)
    a_orif = validate_finite(params.get("orifice_area_m2", 0.01), "orifice_area_m2", positive=True)
    if a_orif > a_tank:
        raise ValueError("orifice_area_m2 must be <= tank_area_m2")
    h0 = validate_finite(params.get("initial_height_m", 2.0), "initial_height_m", nonnegative=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    coeff = a_orif / a_tank

    message = "RK4 produced a negative water height; use more steps or end before the tank empties"

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        h = s[0]
        if h < 0.0:
            raise ValueError(message)
        outflow = coeff * math.sqrt(2.0 * g * h)
        return (-outflow, a_tank * outflow)

    result = run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(h0, 0.0),
        rhs=rhs,
        state_names=("height_m", "drained_volume_m3"),
        invariant_fn=lambda _t, s: a_tank * s[0] + s[1] - a_tank * h0,
        sample_count=sample_count,
    )
    # Conservation alone does not detect a final state that has crossed zero.
    if result["height_m"] < 0.0:
        raise ValueError(message)
    return result


def _sim_gas_dissociation(duration_s: float = 10.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    c0 = validate_finite(params.get("c0_mol_l", 0.1), "c0_mol_l", positive=True)
    kf = validate_finite(params.get("k_forward", 0.5), "k_forward", positive=True)
    kr = validate_finite(params.get("k_reverse", 2.0), "k_reverse", positive=True)

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        a2, a1 = s
        rate = kf * a2 - kr * a1 * a1
        return (-rate, 2.0 * rate)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(c0, 0.0),
        rhs=rhs,
        state_names=("reactant_a2_mol_l", "product_a_mol_l"),
        invariant_fn=lambda _t, s: 2.0 * s[0] + s[1] - 2.0 * c0,
        sample_count=sample_count,
    )


def _sim_generalized_enzyme_inhibition(duration_s: float = 5.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    s0 = validate_finite(params.get("substrate0_mm", 5.0), "substrate0_mm", nonnegative=True)
    inh = validate_finite(params.get("inhibitor_mm", 2.0), "inhibitor_mm", nonnegative=True)
    vmax = validate_finite(params.get("vmax_mm_s", 10.0), "vmax_mm_s", positive=True)
    km = validate_finite(params.get("km_mm", 2.0), "km_mm", positive=True)
    ki = validate_finite(params.get("ki_competitive_mm", 2.0), "ki_competitive_mm", positive=True)
    kip = validate_finite(params.get("ki_uncompetitive_mm", 4.0), "ki_uncompetitive_mm", positive=True)
    alpha = 1.0 + inh / ki
    alpha_p = 1.0 + inh / kip

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        sub = max(0.0, s[0])
        rate = (vmax * sub) / (alpha * km + alpha_p * sub)
        return (-rate, rate)

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(s0, 0.0),
        rhs=rhs,
        state_names=("substrate_mm", "product_mm"),
        invariant_fn=lambda _t, s: s[0] + s[1] - s0,
        sample_count=sample_count,
    )


def _sim_morphogen_gradient(duration_s: float = 100.0, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_nodes = validate_positive_int(params.get("num_nodes", 41), "num_nodes")
    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")
    length_um = validate_finite(params.get("length_um", 200.0), "length_um", positive=True)
    c0 = validate_finite(params.get("c0_nm", 100.0), "c0_nm", positive=True)
    diff = validate_finite(params.get("diffusion_um2_s", 25.0), "diffusion_um2_s", positive=True)
    k_dec = validate_finite(params.get("decay_rate_per_s", 0.01), "decay_rate_per_s", positive=True)

    dx = length_um / (n_nodes - 1)
    dt = t_end / n_steps
    alpha = (diff * dt) / (dx * dx)
    decay = k_dec * dt
    if 2.0 * alpha + decay > 1.0:
        raise ValueError("explicit morphogen reaction-diffusion CFL violated")

    c = [0.0] * n_nodes
    c[0] = c0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "mid_conc_nm": c[n_nodes // 2], "end_conc_nm": c[-1]})

    for step in range(1, n_steps + 1):
        c_next = list(c)
        c_next[0] = c0
        for i in range(1, n_nodes - 1):
            c_next[i] = c[i] + alpha * (c[i + 1] - 2.0 * c[i] + c[i - 1]) - decay * c[i]
        c_next[-1] = c[-1] + alpha * (2.0 * c[-2] - 2.0 * c[-1]) - decay * c[-1]
        c = c_next
        if step in sample_idx:
            samples.append({"time_s": step * dt, "mid_conc_nm": c[n_nodes // 2], "end_conc_nm": c[-1]})

    return {
        "mid_conc_nm": c[n_nodes // 2],
        "end_conc_nm": c[-1],
        "cfl_factor": 2.0 * alpha + decay,
        "samples": samples,
    }


def _sim_crustal_geotherm(duration_s: float = 1.0e13, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_nodes = validate_positive_int(params.get("num_nodes", 21), "num_nodes")
    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")
    depth_m = validate_finite(params.get("depth_m", 30000.0), "depth_m", positive=True)
    t_surf = validate_finite(params.get("surface_temp_k", 288.0), "surface_temp_k", positive=True)
    t_base = validate_finite(params.get("base_temp_k", 800.0), "base_temp_k", positive=True)
    alpha_th = validate_finite(params.get("thermal_diffusivity_m2_s", 1.0e-6), "thermal_diffusivity_m2_s", positive=True)
    source_k_per_s = validate_finite(params.get("radiogenic_k_per_s", 5.0e-13), "radiogenic_k_per_s", nonnegative=True)

    dz = depth_m / (n_nodes - 1)
    dt = t_end / n_steps
    cfl = (alpha_th * dt) / (dz * dz)
    if 2.0 * cfl > 1.0:
        raise ValueError("explicit crustal geotherm CFL violated")

    temp = [t_surf + (t_base - t_surf) * (i / (n_nodes - 1)) for i in range(n_nodes)]
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "mid_temp_k": temp[n_nodes // 2]})

    for step in range(1, n_steps + 1):
        t_next = list(temp)
        t_next[0] = t_surf
        t_next[-1] = t_base
        for i in range(1, n_nodes - 1):
            t_next[i] = temp[i] + cfl * (temp[i + 1] - 2.0 * temp[i] + temp[i - 1]) + source_k_per_s * dt
        temp = t_next
        if step in sample_idx:
            samples.append({"time_s": step * dt, "mid_temp_k": temp[n_nodes // 2]})

    return {
        "mid_temp_k": temp[n_nodes // 2],
        "cfl_factor": 2.0 * cfl,
        "samples": samples,
    }


def _sim_couette_viscous(duration_s: float = 0.05, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_nodes = validate_positive_int(params.get("num_nodes", 21), "num_nodes")
    if n_nodes < 5:
        raise ValueError("num_nodes must be >= 5")
    gap_m = validate_finite(params.get("gap_height_m", 0.01), "gap_height_m", positive=True)
    u_top = validate_finite(params.get("plate_speed_mps", 1.0), "plate_speed_mps", nonnegative=True)
    nu = validate_finite(params.get("kinematic_viscosity_m2_s", 1.0e-3), "kinematic_viscosity_m2_s", positive=True)

    dy = gap_m / (n_nodes - 1)
    dt = t_end / n_steps
    cfl = (nu * dt) / (dy * dy)
    if 2.0 * cfl > 1.0:
        raise ValueError("explicit Couette viscous diffusion CFL violated")

    u = [0.0] * n_nodes
    u[-1] = u_top
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "mid_speed_mps": u[n_nodes // 2]})

    for step in range(1, n_steps + 1):
        u_next = list(u)
        u_next[0] = 0.0
        u_next[-1] = u_top
        for i in range(1, n_nodes - 1):
            u_next[i] = u[i] + cfl * (u[i + 1] - 2.0 * u[i] + u[i - 1])
        u = u_next
        if step in sample_idx:
            samples.append({"time_s": step * dt, "mid_speed_mps": u[n_nodes // 2]})

    return {
        "mid_speed_mps": u[n_nodes // 2],
        "cfl_factor": 2.0 * cfl,
        "samples": samples,
    }


def _sim_diffraction_grating(duration_s: float = 0.6, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_rad = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    d = validate_finite(params.get("grating_pitch_m", 2.0e-6), "grating_pitch_m", positive=True)
    lam = validate_finite(params.get("wavelength_m", 5.0e-7), "wavelength_m", positive=True)
    n_slits = validate_positive_int(params.get("num_slits", 8), "num_slits")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak = 0.0
    last_i = 0.0
    for step in range(n_steps + 1):
        theta = (max_rad * step) / n_steps
        phi = (2.0 * math.pi * d * math.sin(theta)) / lam
        half_phi = 0.5 * phi
        if abs(math.sin(half_phi)) < 1e-12:
            val = 1.0
        else:
            val = (math.sin(n_slits * half_phi) / (n_slits * math.sin(half_phi))) ** 2
        peak = max(peak, val)
        last_i = val
        if step in sample_idx:
            samples.append({"angle_rad": theta, "intensity": val})

    return {
        "peak_intensity": peak,
        "final_intensity": last_i,
        "samples": samples,
    }


def _sim_diatomic_bond_verlet(duration_s: float = 5.0e-14, steps: int = 1000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m1 = validate_finite(params.get("mass1_amu", 1.007825), "mass1_amu", positive=True)
    m2 = validate_finite(params.get("mass2_amu", 34.96885), "mass2_amu", positive=True)
    k = validate_finite(params.get("spring_k_n_per_m", 516.0), "spring_k_n_per_m", positive=True)
    dx0 = validate_finite(params.get("dx0_m", 1.0e-11), "dx0_m")
    mu_kg = ((m1 * m2) / (m1 + m2)) * 1.66053906660e-27

    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(dx0,),
        v0=(0.0,),
        accel_fn=lambda q: (-(k / mu_kg) * q[0],),
        q_names=("stretch_m",),
        v_names=("velocity_mps",),
        energy_fn=lambda q, v: 0.5 * mu_kg * v[0] * v[0] + 0.5 * k * q[0] * q[0],
        sample_count=sample_count,
    )


def _sim_repeated_dosing_pk(duration_s: float = 36.0, steps: int = 720, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dose = validate_finite(params.get("dose_mg", 100.0), "dose_mg", nonnegative=True)
    ke = validate_finite(params.get("ke_per_h", 0.2), "ke_per_h", positive=True)
    interval = validate_finite(params.get("interval_h", 6.0), "interval_h", positive=True)

    dt = t_end / n_steps
    amount = dose
    eliminated = 0.0
    total_dosed = dose
    next_dose_t = interval
    max_err = 0.0

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_h": 0.0, "amount_mg": amount, "eliminated_mg": eliminated})

    for step in range(1, n_steps + 1):
        t_cur = (step - 1) * dt
        new_state = rk4_step(lambda _t, s: (-ke * s[0], ke * s[0]), t_cur, (amount, eliminated), dt)
        amount, eliminated = new_state
        t_next = step * dt
        if t_next + 1e-12 >= next_dose_t and next_dose_t < t_end + 1e-12:
            amount += dose
            total_dosed += dose
            next_dose_t += interval
        max_err = max(max_err, abs((amount + eliminated) - total_dosed))
        if step in sample_idx:
            samples.append({"time_h": t_next, "amount_mg": amount, "eliminated_mg": eliminated})

    return {
        "amount_mg": amount,
        "eliminated_mg": eliminated,
        "total_dosed_mg": total_dosed,
        "max_mass_balance_error": max_err,
        "samples": samples,
    }


def _sim_wright_fisher_drift(duration_s: float = 50.0, steps: int = 50, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    gens = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    ne = validate_finite(params.get("effective_pop_ne", 100.0), "effective_pop_ne", positive=True)
    h0 = validate_finite(params.get("h0", 0.5), "h0", positive=True)
    if h0 > 1.0 or 2.0 * ne <= 1.0:
        raise ValueError("invalid Wright-Fisher parameters")

    dg = gens / n_steps
    factor = (1.0 - 1.0 / (2.0 * ne)) ** dg
    h_cur = h0
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"generation": 0.0, "heterozygosity": h_cur, "inbreeding_coeff": 0.0})

    for step in range(1, n_steps + 1):
        h_cur *= factor
        f_cur = 1.0 - h_cur / h0
        max_err = max(max_err, abs((h_cur / h0 + f_cur) - 1.0))
        if step in sample_idx:
            samples.append({"generation": step * dg, "heterozygosity": h_cur, "inbreeding_coeff": f_cur})

    return {
        "expected_heterozygosity": h_cur,
        "inbreeding_coeff": 1.0 - h_cur / h0,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_tidal_gradient(duration_s: float = 2.0e8, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r_min = validate_finite(params.get("r_min_m", 7.0e7), "r_min_m", positive=True)
    r_p = validate_finite(params.get("primary_radius_m", 5.8232e7), "primary_radius_m", positive=True)
    rho_p = validate_finite(params.get("primary_density_kg_m3", 687.0), "primary_density_kg_m3", positive=True)
    rho_s = validate_finite(params.get("satellite_density_kg_m3", 1200.0), "satellite_density_kg_m3", positive=True)
    d_rigid = 1.26 * r_p * ((rho_p / rho_s) ** (1.0 / 3.0))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    ratio = 0.0
    for step in range(n_steps + 1):
        r = r_min + (r_span * step) / n_steps
        # Tidal-to-self-gravity ratio ~ 2 * (rho_p / rho_s) * (R_p / r)^3
        ratio = 2.0 * (rho_p / rho_s) * ((r_p / r) ** 3)
        if step in sample_idx:
            samples.append({"orbital_radius_m": r, "tidal_disruption_ratio": ratio})

    return {
        "rigid_roche_limit_m": d_rigid,
        "final_tidal_ratio": ratio,
        "samples": samples,
    }


def _sim_radioactive_decay_chain(duration_s: float = 100.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    n0 = validate_finite(params.get("parent_n0", 1000.0), "parent_n0", nonnegative=True)
    l1 = validate_finite(params.get("lambda1_per_s", 0.02), "lambda1_per_s", positive=True)
    l2 = validate_finite(params.get("lambda2_per_s", 0.01), "lambda2_per_s", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(n0, 0.0, 0.0),
        rhs=lambda _t, y: (-l1 * y[0], l1 * y[0] - l2 * y[1], l2 * y[1]),
        state_names=("parent_n", "daughter_n", "stable_n"),
        invariant_fn=lambda _t, y: y[0] + y[1] + y[2],
        sample_count=sample_count,
    )


def _sim_bragg_reflection(duration_s: float = 1.5, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_rad = validate_finite(duration_s, "duration_s", positive=True)
    if max_rad > math.pi * 0.5:
        raise ValueError("duration_s (max grazing angle rad) must be <= pi/2")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    d = validate_finite(params.get("plane_spacing_m", 2.82e-10), "plane_spacing_m", positive=True)
    lam = validate_finite(params.get("wavelength_m", 1.54e-10), "wavelength_m", positive=True)
    n_planes = validate_positive_int(params.get("num_planes", 12), "num_planes")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak = 0.0
    last_i = 0.0
    for step in range(n_steps + 1):
        theta = (max_rad * step) / n_steps
        half_phi = (2.0 * math.pi * d * math.sin(theta)) / lam
        denom = math.sin(half_phi)
        if abs(denom) < 1e-12:
            val = 1.0
        else:
            val = (math.sin(n_planes * half_phi) / (n_planes * denom)) ** 2
        peak = max(peak, val)
        last_i = val
        if step in sample_idx:
            samples.append({"grazing_angle_rad": theta, "intensity": val})

    return {
        "peak_intensity": peak,
        "final_intensity": last_i,
        "samples": samples,
    }


def _sim_donnan_equilibration(duration_s: float = 10.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    z = validate_finite(params.get("macromolecule_charge_z", -10.0), "macromolecule_charge_z")
    p = validate_finite(params.get("macromolecule_conc_m", 0.005), "macromolecule_conc_m", nonnegative=True)
    c2 = validate_finite(params.get("salt_conc_side2_m", 0.1), "salt_conc_side2_m", positive=True)
    k_perm = validate_finite(params.get("permeability_rate_per_s", 5.0), "permeability_rate_per_s", positive=True)
    zp = z * p
    na1_0 = max(c2, -zp + 1e-6)
    cl1_0 = na1_0 + zp
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(na1_0, cl1_0),
        rhs=lambda _t, y: (
            k_perm * (c2 * c2 - y[0] * y[1]),
            k_perm * (c2 * c2 - y[0] * y[1]),
        ),
        state_names=("na_side1_m", "cl_side1_m"),
        invariant_fn=lambda _t, y: y[1] - y[0] - zp,
        sample_count=sample_count,
    )


def _sim_lotka_volterra_competition(duration_s: float = 30.0, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r1 = validate_finite(params.get("r1", 0.5), "r1", positive=True)
    k1 = validate_finite(params.get("k1", 100.0), "k1", positive=True)
    a12 = validate_finite(params.get("alpha12", 0.6), "alpha12", positive=True)
    r2 = validate_finite(params.get("r2", 0.4), "r2", positive=True)
    k2 = validate_finite(params.get("k2", 120.0), "k2", positive=True)
    a21 = validate_finite(params.get("alpha21", 0.5), "alpha21", positive=True)
    n1_0 = validate_finite(params.get("n1_0", 10.0), "n1_0", positive=True)
    n2_0 = validate_finite(params.get("n2_0", 15.0), "n2_0", positive=True)

    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dt = t_end / n_steps
    y = (n1_0, n2_0)
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_s": 0.0, "n1": y[0], "n2": y[1]})

    def deriv(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        return (
            r1 * s[0] * (1.0 - (s[0] + a12 * s[1]) / k1),
            r2 * s[1] * (1.0 - (s[1] + a21 * s[0]) / k2),
        )

    for step in range(1, n_steps + 1):
        y = rk4_step(deriv, (step - 1) * dt, y, dt)
        if y[0] < 0.0 or y[1] < 0.0:
            raise ValueError("population became negative")
        if step in sample_idx:
            samples.append({"time_s": step * dt, "n1": y[0], "n2": y[1]})

    return {"n1": y[0], "n2": y[1], "samples": samples}


def _sim_jukes_cantor_substitution(duration_s: float = 20.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    mu = validate_finite(params.get("rate_per_myr", 0.01), "rate_per_myr", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(1.0, 0.0),
        rhs=lambda _t, y: (
            -mu * y[0] + (mu / 3.0) * y[1],
            mu * y[0] - (mu / 3.0) * y[1],
        ),
        state_names=("p_same", "p_diff"),
        invariant_fn=lambda _t, y: y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_magnetic_rail_braking(duration_s: float = 2.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("mass_kg", 0.2), "mass_kg", positive=True)
    l_m = validate_finite(params.get("length_m", 0.5), "length_m", positive=True)
    r_ohm = validate_finite(params.get("resistance_ohm", 0.4), "resistance_ohm", positive=True)
    b = validate_finite(params.get("magnetic_field_t", 0.8), "magnetic_field_t", positive=True)
    ang = validate_finite(params.get("incline_deg", 30.0), "incline_deg", positive=True)
    if ang > 90.0:
        raise ValueError("incline_deg must be <= 90")
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    sin_th = math.sin(math.radians(ang))
    k_damp = (b * b * l_m * l_m) / (m * r_ohm)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            y[1],
            g * sin_th - k_damp * y[1],
            ((b * l_m * y[1]) ** 2) / r_ohm,
        ),
        state_names=("distance_m", "speed_mps", "joule_heat_j"),
        invariant_fn=lambda _t, y: 0.5 * m * y[1] * y[1] + y[2] - m * g * sin_th * y[0],
        sample_count=sample_count,
    )


def _sim_damped_harmonic_oscillator(duration_s: float = 2.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("mass_kg", 1.0), "mass_kg", positive=True)
    k = validate_finite(params.get("spring_k_n_per_m", 16.0), "spring_k_n_per_m", positive=True)
    c = validate_finite(params.get("damping_c_n_s_m", 0.8), "damping_c_n_s_m", nonnegative=True)
    x0 = validate_finite(params.get("x0_m", 0.1), "x0_m")
    v0 = validate_finite(params.get("v0_mps", 0.0), "v0_mps")
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(x0, v0, 0.0),
        rhs=lambda _t, y: (
            y[1],
            -(k / m) * y[0] - (c / m) * y[1],
            c * y[1] * y[1],
        ),
        state_names=("position_m", "velocity_mps", "dissipated_energy_j"),
        invariant_fn=lambda _t, y: 0.5 * m * y[1] * y[1] + 0.5 * k * y[0] * y[0] + y[2],
        sample_count=sample_count,
    )


def _sim_stefan_boltzmann_cooling(duration_s: float = 200.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t0 = validate_finite(params.get("temp_initial_k", 1000.0), "temp_initial_k", positive=True)
    t_env = validate_finite(params.get("temp_env_k", 300.0), "temp_env_k", nonnegative=True)
    c_th = validate_finite(params.get("heat_capacity_j_k", 100.0), "heat_capacity_j_k", positive=True)
    area = validate_finite(params.get("area_m2", 0.05), "area_m2", positive=True)
    eps = validate_finite(params.get("emissivity", 1.0), "emissivity", positive=True)
    if eps > 1.0:
        raise ValueError("emissivity must be <= 1.0")
    k_rad = eps * 5.670374419e-8 * area
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(t0, 0.0),
        rhs=lambda _t, y: (
            -(k_rad / c_th) * (y[0] ** 4 - t_env ** 4),
            k_rad * (y[0] ** 4 - t_env ** 4),
        ),
        state_names=("temp_k", "radiated_energy_j"),
        invariant_fn=lambda _t, y: c_th * y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_doppler_wavefront_sweep(duration_s: float = 0.8, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_mach = validate_finite(duration_s, "duration_s", positive=True)
    if max_mach >= 1.0:
        raise ValueError("duration_s (max source Mach) must be < 1.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    f0 = validate_finite(params.get("source_freq_hz", 440.0), "source_freq_hz", positive=True)
    vo_mach = validate_finite(params.get("observer_mach", 0.05), "observer_mach")
    if vo_mach <= -1.0:
        raise ValueError("observer_mach must be > -1.0")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    f_obs = f0
    lam_ratio = 1.0
    for step in range(n_steps + 1):
        mach_s = (max_mach * step) / n_steps
        f_obs = f0 * ((1.0 + vo_mach) / (1.0 - mach_s))
        lam_ratio = 1.0 - mach_s
        if step in sample_idx:
            samples.append({"source_mach": mach_s, "observed_freq_hz": f_obs, "wavelength_ratio": lam_ratio})

    return {
        "final_observed_freq_hz": f_obs,
        "final_wavelength_ratio": lam_ratio,
        "samples": samples,
    }


def _sim_chemostat_monod(duration_s: float = 20.0, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_rate = validate_finite(params.get("dilution_rate_per_h", 0.2), "dilution_rate_per_h", nonnegative=True)
    mu_max = validate_finite(params.get("mu_max_per_h", 0.5), "mu_max_per_h", positive=True)
    ks = validate_finite(params.get("ks_g_l", 0.1), "ks_g_l", positive=True)
    s_in = validate_finite(params.get("s_in_g_l", 2.0), "s_in_g_l", positive=True)
    y_xs = validate_finite(params.get("yield_x_s", 0.4), "yield_x_s", positive=True)
    x0 = validate_finite(params.get("x0_g_l", 0.1), "x0_g_l", positive=True)
    s0 = validate_finite(params.get("s0_g_l", 1.5), "s0_g_l", nonnegative=True)

    def mu_fn(s_val: float) -> float:
        return (mu_max * s_val) / (ks + s_val) if s_val > 0.0 else 0.0

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(x0, s0, 0.0, 0.0),
        rhs=lambda _t, y: (
            (mu_fn(y[1]) - d_rate) * y[0],
            d_rate * (s_in - y[1]) - (mu_fn(y[1]) / y_xs) * y[0],
            d_rate * y[0],
            d_rate * y[1],
        ),
        state_names=("biomass_g_l", "substrate_g_l", "outflow_biomass_g_l", "outflow_substrate_g_l"),
        invariant_fn=lambda t, y: y[0] + y_xs * y[1] + y[2] + y_xs * y[3] - y_xs * d_rate * s_in * t,
        sample_count=sample_count,
    )


def _sim_pcr_amplification(duration_s: float = 30.0, steps: int = 30, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    validate_finite(duration_s, "duration_s", positive=True)
    n_cycles = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n0 = validate_finite(params.get("n0_copies", 100.0), "n0_copies", positive=True)
    eff = validate_finite(params.get("efficiency", 0.95), "efficiency", positive=True)
    if eff > 1.0:
        raise ValueError("efficiency must be <= 1.0")
    k_cap = validate_finite(params.get("primer_capacity_copies", 1.0e11), "primer_capacity_copies", positive=True)
    if k_cap <= n0:
        raise ValueError("primer_capacity_copies must be > n0_copies")

    copies = n0
    primers = k_cap - n0
    max_err = 0.0
    sample_idx = sample_indices(n_cycles, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"cycle": 0.0, "copies": copies, "primer_remaining": primers})

    for cyc in range(1, n_cycles + 1):
        delta = copies * eff * (primers / k_cap)
        copies += delta
        primers -= delta
        max_err = max(max_err, abs((copies + primers) - k_cap))
        if cyc in sample_idx:
            samples.append({"cycle": float(cyc), "copies": copies, "primer_remaining": primers})

    return {
        "final_copies": copies,
        "primer_remaining": primers,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_hydrostatic_atmosphere(duration_s: float = 5000.0, steps: int = 250, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    z_max = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    p0 = validate_finite(params.get("surface_pressure_pa", 101325.0), "surface_pressure_pa", positive=True)
    t0 = validate_finite(params.get("surface_temp_k", 288.15), "surface_temp_k", positive=True)
    gamma = validate_finite(params.get("lapse_rate_k_per_m", 0.0065), "lapse_rate_k_per_m", nonnegative=True)
    m_air = validate_finite(params.get("molar_mass_kg_mol", 0.0289644), "molar_mass_kg_mol", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    if t0 - gamma * z_max <= 0.0:
        raise ValueError("altitude exceeds polytropic atmosphere top (T <= 0 K)")

    r_gas = 8.314462618
    dz = z_max / n_steps if n_steps > 0 else 0.0
    p_cur = p0
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"altitude_m": 0.0, "pressure_pa": p_cur, "temperature_k": t0})

    def dp_dz(z_val: float, s: tuple[float, ...]) -> tuple[float, ...]:
        t_val = t0 - gamma * z_val
        return (-(s[0] * m_air * g) / (r_gas * t_val),)

    for step in range(1, n_steps + 1):
        z_prev = (step - 1) * dz
        p_cur = rk4_step(dp_dz, z_prev, (p_cur,), dz)[0]
        z_next = step * dz
        t_next = t0 - gamma * z_next
        if gamma == 0.0:
            p_exact = p0 * math.exp(-(m_air * g * z_next) / (r_gas * t0))
        else:
            p_exact = p0 * ((t_next / t0) ** ((m_air * g) / (r_gas * gamma)))
        max_err = max(max_err, abs(p_cur - p_exact) / p0)
        if step in sample_idx:
            samples.append({"altitude_m": z_next, "pressure_pa": p_cur, "temperature_k": t_next})

    return {
        "pressure_pa": p_cur,
        "max_relative_profile_error": max_err,
        "samples": samples,
    }


def _sim_fresnel_incidence_sweep(duration_s: float = 1.5, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_rad = validate_finite(duration_s, "duration_s", positive=True)
    if max_rad >= math.pi * 0.5:
        raise ValueError("duration_s (max incidence rad) must be < pi/2")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n1 = validate_finite(params.get("n1", 1.0), "n1", positive=True)
    n2 = validate_finite(params.get("n2", 1.5), "n2", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_rp = 1.0
    last_rs = 0.0
    for step in range(n_steps + 1):
        theta_i = (max_rad * step) / n_steps
        sin_t = (n1 / n2) * math.sin(theta_i)
        if sin_t >= 1.0:
            rs = 1.0
            rp = 1.0
        else:
            theta_t = math.asin(sin_t)
            cos_i = math.cos(theta_i)
            cos_t = math.cos(theta_t)
            rs = ((n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)) ** 2
            rp = ((n1 * cos_t - n2 * cos_i) / (n1 * cos_t + n2 * cos_i)) ** 2
        min_rp = min(min_rp, rp)
        last_rs = rs
        if step in sample_idx:
            samples.append({"incidence_rad": theta_i, "reflectance_s": rs, "reflectance_p": rp})

    return {
        "min_reflectance_p": min_rp,
        "final_reflectance_s": last_rs,
        "samples": samples,
    }


def _sim_venturi_pressure_profile(duration_s: float = 1.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length_m = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    d1 = validate_finite(params.get("diameter1_m", 0.1), "diameter1_m", positive=True)
    d2 = validate_finite(params.get("diameter2_m", 0.05), "diameter2_m", positive=True)
    v1 = validate_finite(params.get("velocity1_mps", 1.5), "velocity1_mps", nonnegative=True)
    rho = validate_finite(params.get("fluid_density_kg_m3", 1000.0), "fluid_density_kg_m3", positive=True)
    p1 = validate_finite(params.get("inlet_pressure_pa", 101325.0), "inlet_pressure_pa", positive=True)

    total_head = p1 + 0.5 * rho * v1 * v1
    a1 = math.pi * (0.5 * d1) ** 2
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_p = total_head
    max_err = 0.0
    for step in range(n_steps + 1):
        x = (length_m * step) / n_steps
        throat_weight = math.sin(math.pi * x / length_m) ** 2
        d_x = d1 - (d1 - d2) * throat_weight
        a_x = math.pi * (0.5 * d_x) ** 2
        v_x = v1 * (a1 / a_x)
        p_x = total_head - 0.5 * rho * v_x * v_x
        min_p = min(min_p, p_x)
        max_err = max(max_err, abs((p_x + 0.5 * rho * v_x * v_x) - total_head))
        if step in sample_idx:
            samples.append({"x_m": x, "velocity_mps": v_x, "pressure_pa": p_x})

    return {
        "min_pressure_pa": min_p,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_relativistic_muon_flux(duration_s: float = 10000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    beta = validate_finite(params.get("beta", 0.995), "beta", positive=True)
    if beta >= 1.0:
        raise ValueError("beta must be < 1.0")
    tau0 = validate_finite(params.get("proper_lifetime_s", 2.19698e-6), "proper_lifetime_s", positive=True)
    n0 = validate_finite(params.get("initial_flux", 1000.0), "initial_flux", nonnegative=True)
    c_light = 299792458.0
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)
    decay_per_m = 1.0 / (beta * c_light * gamma * tau0)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(n0, 0.0),
        rhs=lambda _z, y: (-decay_per_m * y[0], decay_per_m * y[0]),
        state_names=("surviving_flux", "decayed_flux"),
        invariant_fn=lambda _z, y: y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_butler_volmer_sweep(duration_s: float = 0.25, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_eta = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    j0 = validate_finite(params.get("exchange_current_a_m2", 1.0), "exchange_current_a_m2", positive=True)
    alpha = validate_finite(params.get("alpha_transfer", 0.5), "alpha_transfer", positive=True)
    if alpha >= 1.0:
        raise ValueError("alpha_transfer must be < 1.0")
    n_e = validate_positive_int(params.get("n_electrons", 1), "n_electrons")
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    f_rt = (n_e * 96485.33212) / (8.314462618 * temp)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    last_j = 0.0
    for step in range(n_steps + 1):
        eta = -max_eta + (2.0 * max_eta * step) / n_steps
        j_net = j0 * (math.exp(alpha * f_rt * eta) - math.exp(-(1.0 - alpha) * f_rt * eta))
        last_j = j_net
        if step in sample_idx:
            samples.append({"overpotential_v": eta, "net_current_a_m2": j_net})

    return {
        "final_net_current_a_m2": last_j,
        "samples": samples,
    }


def _sim_central_dogma_expression(duration_s: float = 3600.0, steps: int = 360, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    km = validate_finite(params.get("transcription_rate_per_s", 0.05), "transcription_rate_per_s", nonnegative=True)
    gm = validate_finite(params.get("mrna_decay_per_s", 0.002), "mrna_decay_per_s", positive=True)
    kp = validate_finite(params.get("translation_rate_per_s", 0.1), "translation_rate_per_s", nonnegative=True)
    gp = validate_finite(params.get("protein_decay_per_s", 0.0005), "protein_decay_per_s", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            km - gm * y[0],
            kp * y[0] - gp * y[1],
            gm * y[0],
        ),
        state_names=("mrna_count", "protein_count", "decayed_mrna"),
        invariant_fn=lambda t, y: y[0] + y[2] - km * t,
        sample_count=sample_count,
    )


def _sim_seismic_ps_travel_sweep(duration_s: float = 120000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_dist = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    vp = validate_finite(params.get("vp_mps", 6500.0), "vp_mps", positive=True)
    vs = validate_finite(params.get("vs_mps", 3700.0), "vs_mps", positive=True)
    if vp <= vs:
        raise ValueError("vp_mps must be > vs_mps")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    last_lag = 0.0
    for step in range(n_steps + 1):
        dist = (max_dist * step) / n_steps
        tp = dist / vp
        ts = dist / vs
        last_lag = ts - tp
        if step in sample_idx:
            samples.append({"distance_m": dist, "p_travel_time_s": tp, "s_travel_time_s": ts, "ps_lag_s": last_lag})

    return {
        "final_ps_lag_s": last_lag,
        "samples": samples,
    }


def _sim_acoustic_pipe_mode_sweep(duration_s: float = 0.85, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    length_m = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    k = validate_positive_int(params.get("harmonic_k", 1), "harmonic_k")
    closed = bool(params.get("closed_one_end", True))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak_amp = 0.0
    last_disp = 0.0
    for step in range(n_steps + 1):
        x = (length_m * step) / n_steps
        phase = ((2 * k - 1) * math.pi * x) / (2.0 * length_m) if closed else (k * math.pi * x) / length_m
        disp = abs(math.sin(phase))
        peak_amp = max(peak_amp, disp)
        last_disp = disp
        if step in sample_idx:
            samples.append({"position_m": x, "displacement_envelope": disp})

    return {
        "peak_envelope": peak_amp,
        "open_end_envelope": last_disp,
        "samples": samples,
    }


def _sim_em_skin_attenuation(duration_s: float = 5.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    n_depths = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    freq = validate_finite(params.get("frequency_hz", 1.0e6), "frequency_hz", positive=True)
    sigma = validate_finite(params.get("conductivity_s_m", 5.96e7), "conductivity_s_m", positive=True)
    mu_r = validate_finite(params.get("relative_permeability", 1.0), "relative_permeability", positive=True)
    delta = math.sqrt(2.0 / (2.0 * math.pi * freq * mu_r * 4.0e-7 * math.pi * sigma))

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    amp = 1.0
    for step in range(n_steps + 1):
        z = (n_depths * delta * step) / n_steps
        amp = math.exp(-z / delta)
        absorbed = 1.0 - amp * amp
        max_err = max(max_err, abs((amp * amp + absorbed) - 1.0))
        if step in sample_idx:
            samples.append({"depth_m": z, "field_amplitude": amp, "absorbed_fraction": absorbed})

    return {
        "skin_depth_m": delta,
        "final_amplitude": amp,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_quantum_tunneling_sweep(duration_s: float = 4.8, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_e_ev = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    v0_ev = validate_finite(params.get("barrier_height_ev", 5.0), "barrier_height_ev", positive=True)
    if max_e_ev >= v0_ev:
        raise ValueError("duration_s (max particle energy eV) must be < barrier_height_ev")
    width_m = validate_finite(params.get("barrier_width_m", 5.0e-10), "barrier_width_m", positive=True)
    mass_kg = validate_finite(params.get("particle_mass_kg", 9.1093837015e-31), "particle_mass_kg", positive=True)
    e_charge = 1.602176634e-19
    hbar = 6.62607015e-34 / (2.0 * math.pi)
    min_e = validate_finite(params.get("min_energy_ev", 0.2), "min_energy_ev", positive=True)
    if min_e >= max_e_ev:
        raise ValueError("min_energy_ev must be < duration_s")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_err = 0.0
    trans = 0.0
    for step in range(n_steps + 1):
        e_ev = min_e + ((max_e_ev - min_e) * step) / n_steps
        kappa = math.sqrt(2.0 * mass_kg * (v0_ev - e_ev) * e_charge) / hbar
        sinh_ka = math.sinh(kappa * width_m)
        trans = 1.0 / (1.0 + ((v0_ev * v0_ev) / (4.0 * e_ev * (v0_ev - e_ev))) * sinh_ka * sinh_ka)
        refl = 1.0 - trans
        max_err = max(max_err, abs((trans + refl) - 1.0))
        if step in sample_idx:
            samples.append({"energy_ev": e_ev, "transmission_prob": trans, "reflection_prob": refl})

    return {
        "final_transmission_prob": trans,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_colligative_molality_sweep(duration_s: float = 2.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_m = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    i_vh = validate_finite(params.get("vant_hoff_i", 2.0), "vant_hoff_i", positive=True)
    kf = validate_finite(params.get("kf_k_kg_mol", 1.86), "kf_k_kg_mol", nonnegative=True)
    kb = validate_finite(params.get("kb_k_kg_mol", 0.512), "kb_k_kg_mol", nonnegative=True)
    p0 = validate_finite(params.get("pure_vapor_pressure_pa", 3169.0), "pure_vapor_pressure_pa", positive=True)
    n_solv = 1.0 / 0.01801528

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    dt_f = 0.0
    p_vap = p0
    for step in range(n_steps + 1):
        m = (max_m * step) / n_steps
        dt_f = i_vh * kf * m
        dt_b = i_vh * kb * m
        p_vap = (n_solv / (n_solv + i_vh * m)) * p0
        if step in sample_idx:
            samples.append({"molality_mol_kg": m, "freezing_depression_k": dt_f, "boiling_elevation_k": dt_b, "vapor_pressure_pa": p_vap})

    return {
        "final_freezing_depression_k": dt_f,
        "final_vapor_pressure_pa": p_vap,
        "samples": samples,
    }


def _sim_cytokine_receptor_binding(duration_s: float = 600.0, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    l0 = validate_finite(params.get("ligand_nm", 10.0), "ligand_nm", nonnegative=True)
    r0 = validate_finite(params.get("receptor_nm", 5.0), "receptor_nm", nonnegative=True)
    kon = validate_finite(params.get("k_on_per_nm_s", 1.0e-3), "k_on_per_nm_s", positive=True)
    koff = validate_finite(params.get("k_off_per_s", 0.01), "k_off_per_s", nonnegative=True)
    kint = validate_finite(params.get("k_int_per_s", 0.002), "k_int_per_s", nonnegative=True)
    ksyn = validate_finite(params.get("receptor_synthesis_nm_s", 0.01), "receptor_synthesis_nm_s", nonnegative=True)
    kdeg = validate_finite(params.get("receptor_deg_per_s", 0.001), "receptor_deg_per_s", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(l0, r0, 0.0, 0.0),
        rhs=lambda _t, y: (
            -kon * y[0] * y[1] + koff * y[2],
            ksyn - kdeg * y[1] - kon * y[0] * y[1] + koff * y[2],
            kon * y[0] * y[1] - (koff + kint) * y[2],
            kint * y[2],
        ),
        state_names=("free_ligand_nm", "free_receptor_nm", "bound_complex_nm", "internalized_ligand_nm"),
        invariant_fn=lambda _t, y: y[0] + y[2] + y[3],
        sample_count=sample_count,
    )


def _sim_allee_population(duration_s: float = 20.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("growth_rate_per_yr", 0.4), "growth_rate_per_yr", positive=True)
    k_cap = validate_finite(params.get("carrying_capacity_k", 1000.0), "carrying_capacity_k", positive=True)
    a_thr = validate_finite(params.get("allee_threshold_a", 150.0), "allee_threshold_a", positive=True)
    if a_thr >= k_cap:
        raise ValueError("allee_threshold_a must be < carrying_capacity_k")
    n0 = validate_finite(params.get("n0", 200.0), "n0", nonnegative=True)

    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dt = t_end / n_steps
    pop = n0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"time_yr": 0.0, "population": pop})

    def deriv(_t: float, s: tuple[float, ...]) -> tuple[float, ...]:
        return (r * s[0] * (1.0 - s[0] / k_cap) * (s[0] / a_thr - 1.0),)

    for step in range(1, n_steps + 1):
        pop = max(0.0, rk4_step(deriv, (step - 1) * dt, (pop,), dt)[0])
        if step in sample_idx:
            samples.append({"time_yr": step * dt, "population": pop})

    return {
        "final_population": pop,
        "persisted": 1.0 if pop > a_thr else 0.0,
        "samples": samples,
    }


def _sim_dc_motor_spinup(duration_s: float = 0.5, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_app = validate_finite(params.get("applied_voltage_v", 12.0), "applied_voltage_v", nonnegative=True)
    r_ohm = validate_finite(params.get("resistance_ohm", 1.2), "resistance_ohm", positive=True)
    k_em = validate_finite(params.get("motor_constant_n_m_a", 0.2), "motor_constant_n_m_a", positive=True)
    j_rot = validate_finite(params.get("rotor_inertia_kg_m2", 0.004), "rotor_inertia_kg_m2", positive=True)
    b_load = validate_finite(params.get("viscous_load_n_m_s", 0.01), "viscous_load_n_m_s", nonnegative=True)

    def current_fn(omega: float) -> float:
        return (v_app - k_em * omega) / r_ohm

    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            (k_em * current_fn(y[0]) - b_load * y[0]) / j_rot,
            v_app * current_fn(y[0]),
            (current_fn(y[0]) ** 2) * r_ohm,
            b_load * y[0] * y[0],
        ),
        state_names=("angular_speed_rad_s", "electrical_input_j", "joule_heat_j", "load_work_j"),
        invariant_fn=lambda _t, y: 0.5 * j_rot * y[0] * y[0] + y[2] + y[3] - y[1],
        sample_count=sample_count,
    )


def _sim_fabry_perot_sweep(duration_s: float = 7.5e-7, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    refl = validate_finite(params.get("reflectivity", 0.9), "reflectivity", positive=True)
    if refl >= 1.0:
        raise ValueError("reflectivity must be < 1.0")
    n_idx = validate_finite(params.get("refractive_index", 1.0), "refractive_index", positive=True)
    lam = validate_finite(params.get("wavelength_m", 5.0e-7), "wavelength_m", positive=True)
    d0 = validate_finite(params.get("d0_m", 1.0e-3), "d0_m", positive=True)
    f_coef = (4.0 * refl) / ((1.0 - refl) ** 2)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak_t = 0.0
    min_t = 1.0
    max_err = 0.0
    for step in range(n_steps + 1):
        d = d0 + (d_span * step) / n_steps
        delta = (4.0 * math.pi * n_idx * d) / lam
        trans = 1.0 / (1.0 + f_coef * (math.sin(0.5 * delta) ** 2))
        refl_eff = 1.0 - trans
        peak_t = max(peak_t, trans)
        min_t = min(min_t, trans)
        max_err = max(max_err, abs((trans + refl_eff) - 1.0))
        if step in sample_idx:
            samples.append({"cavity_spacing_m": d, "transmission": trans, "reflectance": refl_eff})

    return {
        "peak_transmission": peak_t,
        "min_transmission": min_t,
        "max_conservation_error": max_err,
        "samples": samples,
    }


def _sim_vant_hoff_temp_sweep(duration_s: float = 200.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    t_min = validate_finite(params.get("t_min_k", 250.0), "t_min_k", positive=True)
    dh = validate_finite(params.get("delta_h_j_mol", -45000.0), "delta_h_j_mol")
    ds = validate_finite(params.get("delta_s_j_mol_k", -120.0), "delta_s_j_mol_k")
    r_gas = 8.314462618

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    k_eq = 1.0
    dg0 = 0.0
    for step in range(n_steps + 1):
        temp = t_min + (t_span * step) / n_steps
        dg0 = dh - temp * ds
        k_eq = math.exp(-dg0 / (r_gas * temp))
        if step in sample_idx:
            samples.append({"temperature_k": temp, "delta_g0_j_mol": dg0, "k_eq": k_eq})

    return {
        "final_k_eq": k_eq,
        "final_delta_g0_j_mol": dg0,
        "samples": samples,
    }


def _sim_genetic_map_distance_sweep(duration_s: float = 1.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    d_max = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dd = d_max / n_steps
    r_cur = 0.0
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"map_distance_morgans": 0.0, "recomb_fraction": 0.0})

    for step in range(1, n_steps + 1):
        d_prev = (step - 1) * dd
        r_cur = rk4_step(lambda _d, s: (1.0 - 2.0 * s[0],), d_prev, (r_cur,), dd)[0]
        d_next = step * dd
        r_exact = 0.5 * (1.0 - math.exp(-2.0 * d_next))
        max_err = max(max_err, abs(r_cur - r_exact))
        if step in sample_idx:
            samples.append({"map_distance_morgans": d_next, "recomb_fraction": r_cur})

    return {
        "final_recomb_fraction": r_cur,
        "max_profile_error": max_err,
        "samples": samples,
    }


def _sim_alveolar_capillary_o2(duration_s: float = 0.75, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    p_alv = validate_finite(params.get("alveolar_po2_mmhg", 100.0), "alveolar_po2_mmhg", positive=True)
    p_ven = validate_finite(params.get("venous_po2_mmhg", 40.0), "venous_po2_mmhg", nonnegative=True)
    if p_ven > p_alv:
        raise ValueError("venous_po2_mmhg must be <= alveolar_po2_mmhg")
    k_diff = validate_finite(params.get("equilibration_rate_per_s", 4.0), "equilibration_rate_per_s", positive=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(p_ven, 0.0),
        rhs=lambda _t, y: (k_diff * (p_alv - y[0]), k_diff * (p_alv - y[0])),
        state_names=("capillary_po2_mmhg", "o2_transferred_mmhg"),
        invariant_fn=lambda _t, y: y[0] - y[1],
        sample_count=sample_count,
    )


def _sim_hohmann_transfer_verlet(duration_s: float | None = None, steps: int = 2000, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    mass = validate_finite(params.get("central_mass_kg", 5.9722e24), "central_mass_kg", positive=True)
    r1 = validate_finite(params.get("r1_m", 6.771e6), "r1_m", positive=True)
    r2 = validate_finite(params.get("r2_m", 4.2164e7), "r2_m", positive=True)
    if r1 == r2:
        raise ValueError("r1_m and r2_m must differ for orbital transfer")
    mu = 6.67430e-11 * mass
    a_trans = 0.5 * (r1 + r2)
    t_half = math.pi * math.sqrt((a_trans ** 3) / mu) if duration_s is None else duration_s
    v_peri = math.sqrt(mu * (2.0 / r1 - 1.0 / a_trans))

    return run_generalized_verlet(
        duration_s=t_half,
        steps=steps,
        q0=(r1, 0.0),
        v0=(0.0, v_peri),
        accel_fn=lambda q: (
            -mu * q[0] / ((q[0] * q[0] + q[1] * q[1]) ** 1.5),
            -mu * q[1] / ((q[0] * q[0] + q[1] * q[1]) ** 1.5),
        ),
        q_names=("x_m", "y_m"),
        v_names=("vx_mps", "vy_mps"),
        energy_fn=lambda q, v: 0.5 * (v[0] * v[0] + v[1] * v[1]) - mu / math.sqrt(q[0] * q[0] + q[1] * q[1]),
        sample_count=sample_count,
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
    omega = validate_finite(params.get("earth_omega_rad_s", 7.2921159e-5), "earth_omega_rad_s", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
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
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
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
    eps0 = 8.8541878128e-12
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
    mass = validate_finite(params.get("stellar_mass_kg", 1.98847e30), "stellar_mass_kg", positive=True)
    r_ref = validate_finite(params.get("radius_m", 6.9634e8), "radius_m", positive=True)
    g_grav = (6.67430e-11 * mass) / (r_ref * r_ref)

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


def _sim_gauss_sphere_radial(duration_s: float = 0.3, steps: int = 300, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r_max = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    q = validate_finite(params.get("total_charge_c", 1.0e-6), "total_charge_c")
    r_sph = validate_finite(params.get("sphere_radius_m", 0.1), "sphere_radius_m", positive=True)
    eps_r = validate_finite(params.get("relative_permittivity", 1.0), "relative_permittivity", positive=True)
    k_coul = 1.0 / (4.0 * math.pi * 8.8541878128e-12)

    def e_at(r_val: float) -> float:
        if r_val <= r_sph:
            return (k_coul / eps_r) * (q * r_val) / (r_sph ** 3)
        return (k_coul * q) / (r_val * r_val)

    def v_exact(r_val: float) -> float:
        if r_val <= r_sph:
            return (k_coul * q / r_sph) * (1.0 + (1.0 / (2.0 * eps_r)) * (1.0 - (r_val / r_sph) ** 2))
        return (k_coul * q) / r_val

    v0 = v_exact(0.0)
    dr = r_max / n_steps
    v_cur = v0
    max_err = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append({"radial_r_m": 0.0, "electric_field_v_m": 0.0, "potential_v": v_cur})

    for step in range(1, n_steps + 1):
        r_prev = (step - 1) * dr
        v_cur = rk4_step(lambda r_val, _s: (-e_at(r_val),), r_prev, (v_cur,), dr)[0]
        r_next = step * dr
        max_err = max(max_err, abs(v_cur - v_exact(r_next)) / max(1.0, abs(v0)))
        if step in sample_idx:
            samples.append({"radial_r_m": r_next, "electric_field_v_m": e_at(r_next), "potential_v": v_cur})

    return {
        "potential_v": v_cur,
        "max_relative_profile_error": max_err,
        "samples": samples,
    }


def _sim_coupled_pendulum_verlet(duration_s: float = 10.0, steps: int = 500, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    m = validate_finite(params.get("mass_kg", 0.5), "mass_kg", positive=True)
    l_m = validate_finite(params.get("length_m", 1.0), "length_m", positive=True)
    k_c = validate_finite(params.get("coupling_k_n_per_m", 1.0), "coupling_k_n_per_m", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    th1_0 = validate_finite(params.get("theta1_0_rad", 0.1), "theta1_0_rad")
    th2_0 = validate_finite(params.get("theta2_0_rad", 0.0), "theta2_0_rad")
    omega_g = g / l_m
    omega_k = k_c / m
    return run_generalized_verlet(
        duration_s=duration_s,
        steps=steps,
        q0=(th1_0, th2_0),
        v0=(0.0, 0.0),
        accel_fn=lambda q: (
            -omega_g * q[0] - omega_k * (q[0] - q[1]),
            -omega_g * q[1] + omega_k * (q[0] - q[1]),
        ),
        q_names=("theta1_rad", "theta2_rad"),
        v_names=("omega1_rad_s", "omega2_rad_s"),
        energy_fn=lambda q, v: (
            0.5 * m * (l_m * l_m) * (v[0] * v[0] + v[1] * v[1])
            + 0.5 * m * g * l_m * (q[0] * q[0] + q[1] * q[1])
            + 0.5 * k_c * (l_m * (q[0] - q[1])) ** 2
        ),
        sample_count=sample_count,
    )


def _sim_marcus_driving_force_sweep(duration_s: float = 1.6, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_drive = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lam = validate_finite(params.get("reorganization_ev", 0.8), "reorganization_ev", positive=True)
    k0 = validate_finite(params.get("prefactor_per_s", 1.0e12), "prefactor_per_s", positive=True)
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    e_kb_t = 1.602176634e-19 / (1.380649e-23 * temp)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    peak_rate = 0.0
    last_rate = 0.0
    for step in range(n_steps + 1):
        drive = (max_drive * step) / n_steps
        dg_star = ((lam - drive) ** 2) / (4.0 * lam)
        rate = k0 * math.exp(-dg_star * e_kb_t)
        peak_rate = max(peak_rate, rate)
        last_rate = rate
        if step in sample_idx:
            samples.append({"driving_force_ev": drive, "rate_constant_per_s": rate})

    return {
        "peak_rate_constant_per_s": peak_rate,
        "final_rate_constant_per_s": last_rate,
        "samples": samples,
    }


def _sim_protein_folding_chevron(duration_s: float = 8.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_c = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    kf0 = validate_finite(params.get("kf0_per_s", 100.0), "kf0_per_s", positive=True)
    ku0 = validate_finite(params.get("ku0_per_s", 0.01), "ku0_per_s", positive=True)
    mf = validate_finite(params.get("mf_per_m", 1.5), "mf_per_m", positive=True)
    mu = validate_finite(params.get("mu_per_m", 0.8), "mu_per_m", positive=True)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_k_obs = float("inf")
    folded = 1.0
    for step in range(n_steps + 1):
        conc = (max_c * step) / n_steps
        kf = kf0 * math.exp(-mf * conc)
        ku = ku0 * math.exp(mu * conc)
        k_obs = kf + ku
        folded = kf / k_obs
        min_k_obs = min(min_k_obs, k_obs)
        if step in sample_idx:
            samples.append({"denaturant_m": conc, "observed_rate_per_s": k_obs, "folded_fraction": folded})

    return {
        "min_observed_rate_per_s": min_k_obs,
        "final_folded_fraction": folded,
        "samples": samples,
    }


def _sim_renal_clearance_washout(duration_s: float = 120.0, steps: int = 240, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_dist = validate_finite(params.get("distribution_volume_ml", 14000.0), "distribution_volume_ml", positive=True)
    cl = validate_finite(params.get("clearance_ml_min", 120.0), "clearance_ml_min", nonnegative=True)
    c0 = validate_finite(params.get("initial_plasma_mg_ml", 0.1), "initial_plasma_mg_ml", nonnegative=True)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(c0, 0.0),
        rhs=lambda _t, y: (-(cl / v_dist) * y[0], cl * y[0]),
        state_names=("plasma_conc_mg_ml", "urine_solute_mg"),
        invariant_fn=lambda _t, y: v_dist * y[0] + y[1],
        sample_count=sample_count,
    )


def _sim_mantle_rayleigh_sweep(duration_s: float = 3000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_dt = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    alpha = validate_finite(params.get("thermal_expansivity_per_k", 3.0e-5), "thermal_expansivity_per_k", positive=True)
    g = validate_finite(params.get("gravity_mps2", 9.80665), "gravity_mps2", positive=True)
    depth = validate_finite(params.get("layer_depth_m", 2.9e6), "layer_depth_m", positive=True)
    kappa = validate_finite(params.get("thermal_diffusivity_m2_s", 1.0e-6), "thermal_diffusivity_m2_s", positive=True)
    nu = validate_finite(params.get("kinematic_viscosity_m2_s", 1.0e17), "kinematic_viscosity_m2_s", positive=True)
    ra_c = validate_finite(params.get("critical_rayleigh", 657.5), "critical_rayleigh", positive=True)
    prefactor = (alpha * g * (depth ** 3)) / (kappa * nu)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    ra = 0.0
    nusselt = 1.0
    for step in range(n_steps + 1):
        dt_k = (max_dt * step) / n_steps
        ra = prefactor * dt_k
        nusselt = (ra / ra_c) ** (1.0 / 3.0) if ra > ra_c else 1.0
        if step in sample_idx:
            samples.append({"delta_temp_k": dt_k, "rayleigh_number": ra, "nusselt_number": nusselt})

    return {
        "final_rayleigh_number": ra,
        "final_nusselt_number": nusselt,
        "samples": samples,
    }


def _sim_crossed_eb_cycloid(duration_s: float = 1.0e-7, steps: int = 400, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    e_y = validate_finite(params.get("e_field_v_m", 1000.0), "e_field_v_m", nonnegative=True)
    b_z = validate_finite(params.get("b_field_t", 0.01), "b_field_t", positive=True)
    q = validate_finite(params.get("charge_c", 1.602176634e-19), "charge_c", positive=True)
    m = validate_finite(params.get("mass_kg", 9.1093837015e-31), "mass_kg", positive=True)
    qm = q / m
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, 0.0, 0.0, 0.0),
        rhs=lambda _t, y: (
            y[2],
            y[3],
            qm * (y[3] * b_z),
            qm * (e_y - y[2] * b_z),
        ),
        state_names=("x_m", "y_m", "vx_mps", "vy_mps"),
        invariant_fn=lambda _t, y: 0.5 * m * (y[2] * y[2] + y[3] * y[3]) - q * e_y * y[1],
        sample_count=sample_count,
    )


def _sim_relativistic_doppler_sweep(duration_s: float = 180.0, steps: int = 180, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_deg = validate_finite(duration_s, "duration_s", positive=True)
    if max_deg > 180.0:
        raise ValueError("duration_s (max angle deg) must be <= 180.0")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    f0 = validate_finite(params.get("rest_freq_hz", 5.0e14), "rest_freq_hz", positive=True)
    beta = validate_finite(params.get("beta", 0.6), "beta", nonnegative=True)
    if beta >= 1.0:
        raise ValueError("beta must be < 1.0")
    gamma = 1.0 / math.sqrt(1.0 - beta * beta)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    f_obs = f0
    z_shift = 0.0
    for step in range(n_steps + 1):
        ang_deg = (max_deg * step) / n_steps
        f_obs = f0 / (gamma * (1.0 - beta * math.cos(math.radians(ang_deg))))
        z_shift = (f0 / f_obs) - 1.0
        if step in sample_idx:
            samples.append({"angle_deg": ang_deg, "observed_freq_hz": f_obs, "redshift_z": z_shift})

    return {
        "final_observed_freq_hz": f_obs,
        "final_redshift_z": z_shift,
        "samples": samples,
    }


def _sim_debye_huckel_ionic_sweep(duration_s: float = 0.05, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_m = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    z_p = validate_positive_int(params.get("cation_charge", 1), "cation_charge")
    z_m = validate_positive_int(params.get("anion_charge", 1), "anion_charge")
    nu_p = validate_positive_int(params.get("nu_cation", 1), "nu_cation")
    nu_m = validate_positive_int(params.get("nu_anion", 1), "nu_anion")
    a_dh = validate_finite(params.get("debye_a", 0.509), "debye_a", positive=True)
    i_factor = 0.5 * (nu_p * z_p * z_p + nu_m * z_m * z_m)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    gamma_pm = 1.0
    ionic_strength = 0.0
    for step in range(n_steps + 1):
        m = (max_m * step) / n_steps
        ionic_strength = i_factor * m
        gamma_pm = 10.0 ** (-a_dh * z_p * z_m * math.sqrt(ionic_strength))
        if step in sample_idx:
            samples.append({"molality_mol_kg": m, "ionic_strength_mol_kg": ionic_strength, "mean_activity_coeff": gamma_pm})

    return {
        "final_ionic_strength_mol_kg": ionic_strength,
        "final_mean_activity_coeff": gamma_pm,
        "samples": samples,
    }


def _sim_ion_channel_voltage_sweep(duration_s: float = 160.0, steps: int = 160, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    v_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    v_min = validate_finite(params.get("v_min_mv", -100.0), "v_min_mv")
    v_half = validate_finite(params.get("half_activation_mv", -30.0), "half_activation_mv")
    k_slope = validate_finite(params.get("slope_factor_mv", 8.0), "slope_factor_mv", positive=True)
    g_max = validate_finite(params.get("max_conductance_ns", 20.0), "max_conductance_ns", nonnegative=True)
    e_rev = validate_finite(params.get("reversal_potential_mv", 60.0), "reversal_potential_mv")

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    p_open = 0.0
    i_cur = 0.0
    for step in range(n_steps + 1):
        v_m = v_min + (v_span * step) / n_steps
        p_open = 1.0 / (1.0 + math.exp(-(v_m - v_half) / k_slope))
        i_cur = g_max * p_open * (v_m - e_rev)
        if step in sample_idx:
            samples.append({"membrane_voltage_mv": v_m, "open_probability": p_open, "channel_current_pa": i_cur})

    return {
        "final_open_probability": p_open,
        "final_channel_current_pa": i_cur,
        "samples": samples,
    }


def _sim_davenport_co2_titration(duration_s: float = 60.0, steps: int = 120, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    pco2_span = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    pco2_min = validate_finite(params.get("pco2_min_mmhg", 20.0), "pco2_min_mmhg", positive=True)
    hco3_0 = validate_finite(params.get("hco3_ref_meq_l", 24.0), "hco3_ref_meq_l", positive=True)
    ph_0 = validate_finite(params.get("ph_ref", 7.4), "ph_ref", positive=True)
    beta_buf = validate_finite(params.get("buffer_slope_meq_l_ph", -21.5), "buffer_slope_meq_l_ph")
    if beta_buf > 0.0:
        raise ValueError("buffer_slope_meq_l_ph must be <= 0.0")
    alpha = 0.0306
    pka = 6.1

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    ph = ph_0
    hco3 = hco3_0
    for step in range(n_steps + 1):
        pco2 = pco2_min + (pco2_span * step) / n_steps
        lo, hi = 6.0, 8.5
        for _ in range(50):
            mid = 0.5 * (lo + hi)
            lhs = hco3_0 + beta_buf * (mid - ph_0)
            rhs = alpha * pco2 * (10.0 ** (mid - pka))
            if lhs > rhs:
                lo = mid
            else:
                hi = mid
        ph = 0.5 * (lo + hi)
        hco3 = hco3_0 + beta_buf * (ph - ph_0)
        if step in sample_idx:
            samples.append({"pco2_mmhg": pco2, "ph": ph, "hco3_meq_l": hco3})

    return {
        "final_ph": ph,
        "final_hco3_meq_l": hco3,
        "samples": samples,
    }


def _sim_lithosphere_age_cooling(duration_s: float = 100.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    age_max = validate_finite(duration_s, "duration_s", positive=True)
    age_min = validate_finite(params.get("age_min_myr", 1.0), "age_min_myr", positive=True)
    if age_min >= age_max:
        raise ValueError("age_min_myr must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    t_m = validate_finite(params.get("mantle_temp_k", 1600.0), "mantle_temp_k", positive=True)
    t_0 = validate_finite(params.get("surface_temp_k", 275.0), "surface_temp_k", positive=True)
    if t_m <= t_0:
        raise ValueError("mantle_temp_k must be > surface_temp_k")
    k_th = validate_finite(params.get("conductivity_w_m_k", 3.1), "conductivity_w_m_k", positive=True)
    kappa = validate_finite(params.get("diffusivity_m2_s", 1.0e-6), "diffusivity_m2_s", positive=True)
    alpha = validate_finite(params.get("thermal_expansivity_per_k", 3.0e-5), "thermal_expansivity_per_k", positive=True)
    rho_m = validate_finite(params.get("mantle_density_kg_m3", 3300.0), "mantle_density_kg_m3", positive=True)
    rho_w = validate_finite(params.get("water_density_kg_m3", 1030.0), "water_density_kg_m3", nonnegative=True)
    d_ridge = validate_finite(params.get("ridge_depth_m", 2500.0), "ridge_depth_m", nonnegative=True)

    dt = t_m - t_0
    sec_per_myr = 1.0e6 * 365.25 * 86400.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    q_surf = 0.0
    depth_m = d_ridge
    for step in range(n_steps + 1):
        age = age_min + ((age_max - age_min) * step) / n_steps
        t_sec = age * sec_per_myr
        q_surf = (k_th * dt) / math.sqrt(math.pi * kappa * t_sec)
        subsidence = ((2.0 * rho_m * alpha * dt) / (rho_m - rho_w)) * math.sqrt((kappa * t_sec) / math.pi)
        depth_m = d_ridge + subsidence
        if step in sample_idx:
            samples.append({"age_myr": age, "heat_flow_w_m2": q_surf, "seafloor_depth_m": depth_m})

    return {
        "final_heat_flow_w_m2": q_surf,
        "final_seafloor_depth_m": depth_m,
        "samples": samples,
    }


def _sim_induced_loop_entry(duration_s: float = 0.05, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    w = validate_finite(params.get("loop_width_m", 0.2), "loop_width_m", positive=True)
    m = validate_finite(params.get("mass_kg", 0.05), "mass_kg", positive=True)
    r_ohm = validate_finite(params.get("resistance_ohm", 0.1), "resistance_ohm", positive=True)
    b = validate_finite(params.get("b_field_t", 0.5), "b_field_t", positive=True)
    v0 = validate_finite(params.get("v0_mps", 4.0), "v0_mps", nonnegative=True)
    k_damp = (b * b * w * w) / (m * r_ohm)
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0, v0, 0.0),
        rhs=lambda _t, y: (
            y[1],
            -k_damp * y[1],
            ((b * w * y[1]) ** 2) / r_ohm,
        ),
        state_names=("distance_entered_m", "speed_mps", "joule_heat_j"),
        invariant_fn=lambda _t, y: 0.5 * m * y[1] * y[1] + y[2],
        sample_count=sample_count,
    )


def _sim_gaussian_wavepacket_sweep(duration_s: float = 1.0e-12, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    sig0 = validate_finite(params.get("initial_width_m", 1.0e-9), "initial_width_m", positive=True)
    m = validate_finite(params.get("mass_kg", 9.1093837015e-31), "mass_kg", positive=True)
    hbar = 6.62607015e-34 / (2.0 * math.pi)
    sigma_p = hbar / (2.0 * sig0)
    tau_spread = (2.0 * m * sig0 * sig0) / hbar

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    sigma_x = sig0
    prod = 0.5 * hbar
    for step in range(n_steps + 1):
        t = (t_end * step) / n_steps
        sigma_x = sig0 * math.sqrt(1.0 + (t / tau_spread) ** 2)
        prod = sigma_x * sigma_p
        if step in sample_idx:
            samples.append({"time_s": t, "position_width_m": sigma_x, "uncertainty_product_j_s": prod})

    return {
        "final_position_width_m": sigma_x,
        "final_uncertainty_product_j_s": prod,
        "samples": samples,
    }


def _sim_brownian_msd_diffusion(duration_s: float = 1.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    r = validate_finite(params.get("particle_radius_m", 1.0e-7), "particle_radius_m", positive=True)
    eta = validate_finite(params.get("viscosity_pa_s", 1.0e-3), "viscosity_pa_s", positive=True)
    temp = validate_finite(params.get("temperature_k", 298.15), "temperature_k", positive=True)
    d_dim = validate_positive_int(params.get("dimension", 3), "dimension")
    diff_coeff = (1.380649e-23 * temp) / (6.0 * math.pi * eta * r)
    slope = 2.0 * d_dim * diff_coeff
    return run_generalized_rk4(
        duration_s=duration_s,
        steps=steps,
        initial_state=(0.0,),
        rhs=lambda _t, _y: (slope,),
        state_names=("msd_m2",),
        invariant_fn=lambda t, y: y[0] - slope * t,
        sample_count=sample_count,
    )


def _sim_competitive_ic50_titration(duration_s: float = 100.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    max_inh = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    lig = validate_finite(params.get("ligand_nm", 10.0), "ligand_nm", nonnegative=True)
    kd = validate_finite(params.get("ligand_kd_nm", 5.0), "ligand_kd_nm", positive=True)
    ki = validate_finite(params.get("inhibitor_ki_nm", 10.0), "inhibitor_ki_nm", positive=True)
    ic50 = ki * (1.0 + lig / kd)
    occ_0 = (lig / kd) / (1.0 + lig / kd)

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    occ = occ_0
    rel = 1.0
    for step in range(n_steps + 1):
        inh = (max_inh * step) / n_steps
        occ = (lig / kd) / (1.0 + lig / kd + inh / ki)
        rel = occ / occ_0 if occ_0 > 0.0 else 0.0
        if step in sample_idx:
            samples.append({"inhibitor_nm": inh, "fractional_occupancy": occ, "relative_activity": rel})

    return {
        "ic50_nm": ic50,
        "final_relative_activity": rel,
        "samples": samples,
    }


def _sim_guyton_venous_return_sweep(duration_s: float = 7.0, steps: int = 140, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    p_msf = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    r_vr = validate_finite(params.get("venous_resistance_mmhg_min_l", 1.4), "venous_resistance_mmhg_min_l", positive=True)
    k_st = validate_finite(params.get("starling_slope_l_min_mmhg", 2.5), "starling_slope_l_min_mmhg", positive=True)
    p_ra_eq = p_msf / (1.0 + k_st * r_vr)
    co_eq = k_st * p_ra_eq

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    min_gap = float("inf")
    for step in range(n_steps + 1):
        p_ra = (p_msf * step) / n_steps
        vr = (p_msf - p_ra) / r_vr
        co = k_st * p_ra
        min_gap = min(min_gap, abs(vr - co))
        if step in sample_idx:
            samples.append({"pra_mmhg": p_ra, "venous_return_l_min": vr, "cardiac_output_l_min": co})

    return {
        "equilibrium_pra_mmhg": p_ra_eq,
        "equilibrium_cardiac_output_l_min": co_eq,
        "min_curve_gap_l_min": min_gap,
        "samples": samples,
    }


def _sim_jeans_escape_temp_sweep(duration_s: float = 2000.0, steps: int = 200, sample_count: int = 0, **params: Any) -> dict[str, Any]:
    t_max = validate_finite(duration_s, "duration_s", positive=True)
    t_min = validate_finite(params.get("t_min_k", 200.0), "t_min_k", positive=True)
    if t_min >= t_max:
        raise ValueError("t_min_k must be < duration_s")
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    m_p = validate_finite(params.get("planet_mass_kg", 5.9722e24), "planet_mass_kg", positive=True)
    r_p = validate_finite(params.get("planet_radius_m", 6.371e6), "planet_radius_m", positive=True)
    m_mol = validate_finite(params.get("molar_mass_kg_mol", 0.00201588), "molar_mass_kg_mol", positive=True)
    g_grav = 6.67430e-11
    r_gas = 8.314462618

    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    jeans_lam = 0.0
    v_rms = 0.0
    for step in range(n_steps + 1):
        temp = t_min + ((t_max - t_min) * step) / n_steps
        v_rms = math.sqrt((3.0 * r_gas * temp) / m_mol)
        jeans_lam = (g_grav * m_p * m_mol) / (r_gas * temp * r_p)
        if step in sample_idx:
            samples.append({"exobase_temp_k": temp, "rms_speed_mps": v_rms, "jeans_parameter": jeans_lam})

    return {
        "final_jeans_parameter": jeans_lam,
        "final_rms_speed_mps": v_rms,
        "samples": samples,
    }


EXAM_SIM_CATALOG = {
    "atwood_incline_motion": _sim_atwood_incline,
    "conical_pendulum_3d": _sim_conical_pendulum,
    "charged_particle_selector": _sim_charged_selector,
    "coupled_three_mass_chain": _sim_three_mass_chain,
    "arrhenius_temperature_ramp": _sim_arrhenius_ramp,
    "carnot_adiabatic_expansion": _sim_adiabatic_expansion,
    "mutation_selection_dynamics": _sim_mutation_selection,
    "seismic_ray_layered_medium": _sim_seismic_ray,
    "banked_curve_motion": _sim_banked_curve,
    "two_body_collision_1d": _sim_two_body_collision,
    "planetary_escape_trajectory": _sim_planetary_escape,
    "wheatstone_bridge_transient": _sim_wheatstone_transient,
    "compton_angle_sweep": _sim_compton_sweep,
    "bohr_radiative_cascade": _sim_bohr_cascade,
    "ideal_gas_otto_cycle": _sim_otto_cycle,
    "helical_cyclotron_3d": _sim_helical_cyclotron,
    "malus_polarizer_sweep": _sim_malus_sweep,
    "faraday_electrolysis_pulse": _sim_faraday_electrolysis,
    "clausius_clapeyron_heating": _sim_clausius_heating,
    "dna_thermal_denaturation": _sim_dna_melting,
    "moist_adiabatic_foehn": _sim_moist_foehn,
    "ac_rlc_resonance": _sim_ac_rlc_resonance,
    "relativistic_constant_force": _sim_relativistic_force,
    "ostwald_dilution_sweep": _sim_ostwald_dilution,
    "repressilator_network": _sim_repressilator,
    "ghk_membrane_relaxation": _sim_ghk_relaxation,
    "friedmann_flat_cosmos": _sim_friedmann_cosmos,
    "rigid_body_rolling_energy": _sim_rigid_rolling,
    "thin_film_wavelength_sweep": _sim_thin_film_sweep,
    "solubility_precipitation_kinetics": _sim_solubility_kinetics,
    "mwc_allosteric_titration": _sim_mwc_titration,
    "ross_macdonald_sim": _sim_ross_macdonald,
    "two_layer_greenhouse_relaxation": _sim_two_layer_greenhouse,
    "infinite_well_probability_sweep": _sim_infinite_well_sweep,
    "rc_lowpass_transient": _sim_rc_lowpass_transient,
    "buffer_perturbation_sweep": _sim_buffer_perturbation,
    "neural_cable_1d_diffusion": _sim_neural_cable_diffusion,
    "saturable_pk_sim": _sim_saturable_pk,
    "ekman_depth_spiral": _sim_ekman_spiral,
    "planck_spectrum_sweep": _sim_planck_spectrum,
    "torricelli_tank_drain": _sim_torricelli_drain,
    "gas_dissociation_kinetics": _sim_gas_dissociation,
    "generalized_enzyme_inhibition_sim": _sim_generalized_enzyme_inhibition,
    "morphogen_gradient_1d": _sim_morphogen_gradient,
    "crustal_geotherm_1d": _sim_crustal_geotherm,
    "couette_viscous_1d": _sim_couette_viscous,
    "diffraction_grating_sweep": _sim_diffraction_grating,
    "diatomic_bond_verlet": _sim_diatomic_bond_verlet,
    "repeated_dosing_pk_sim": _sim_repeated_dosing_pk,
    "wright_fisher_drift_sim": _sim_wright_fisher_drift,
    "tidal_potential_gradient_sweep": _sim_tidal_gradient,
    "radioactive_decay_chain_sim": _sim_radioactive_decay_chain,
    "bragg_reflection_sweep": _sim_bragg_reflection,
    "donnan_equilibration_sim": _sim_donnan_equilibration,
    "lotka_volterra_competition_sim": _sim_lotka_volterra_competition,
    "jukes_cantor_substitution_sim": _sim_jukes_cantor_substitution,
    "magnetic_rail_braking_sim": _sim_magnetic_rail_braking,
    "damped_harmonic_oscillator_sim": _sim_damped_harmonic_oscillator,
    "stefan_boltzmann_cooling_sim": _sim_stefan_boltzmann_cooling,
    "doppler_wavefront_sweep": _sim_doppler_wavefront_sweep,
    "chemostat_monod_sim": _sim_chemostat_monod,
    "pcr_amplification_sim": _sim_pcr_amplification,
    "hydrostatic_atmosphere_profile": _sim_hydrostatic_atmosphere,
    "fresnel_incidence_sweep": _sim_fresnel_incidence_sweep,
    "venturi_pressure_profile": _sim_venturi_pressure_profile,
    "relativistic_muon_flux_sim": _sim_relativistic_muon_flux,
    "butler_volmer_overpotential_sweep": _sim_butler_volmer_sweep,
    "central_dogma_expression_sim": _sim_central_dogma_expression,
    "seismic_ps_travel_sweep": _sim_seismic_ps_travel_sweep,
    "acoustic_pipe_mode_sweep": _sim_acoustic_pipe_mode_sweep,
    "em_skin_attenuation_profile": _sim_em_skin_attenuation,
    "quantum_tunneling_energy_sweep": _sim_quantum_tunneling_sweep,
    "colligative_molality_sweep": _sim_colligative_molality_sweep,
    "cytokine_receptor_binding_sim": _sim_cytokine_receptor_binding,
    "allee_population_sim": _sim_allee_population,
    "dc_motor_spinup_sim": _sim_dc_motor_spinup,
    "fabry_perot_phase_sweep": _sim_fabry_perot_sweep,
    "vant_hoff_temperature_sweep": _sim_vant_hoff_temp_sweep,
    "genetic_map_distance_sweep": _sim_genetic_map_distance_sweep,
    "alveolar_capillary_o2_sim": _sim_alveolar_capillary_o2,
    "hohmann_transfer_verlet": _sim_hohmann_transfer_verlet,
    "helmholtz_axial_field_profile": _sim_helmholtz_axial_field,
    "coriolis_deflection_sim": _sim_coriolis_deflection,
    "autocatalytic_reaction_sim": _sim_autocatalytic_reaction,
    "luria_delbruck_growth_sim": _sim_luria_delbruck_growth,
    "windkessel_cardiac_cycle_sim": _sim_windkessel_cardiac_cycle,
    "water_wave_packet_sweep": _sim_water_wave_packet_sweep,
    "viscoelastic_maxwell_sim": _sim_viscoelastic_maxwell,
    "dielectric_capacitor_sweep": _sim_dielectric_capacitor_sweep,
    "beer_lambert_depth_profile": _sim_beer_lambert_depth,
    "bergman_glucose_insulin_sim": _sim_bergman_glucose_insulin,
    "seir_epidemic_sim": _sim_seir_epidemic,
    "eddington_radiation_sweep": _sim_eddington_radiation_sweep,
    "gauss_sphere_radial_profile": _sim_gauss_sphere_radial,
    "coupled_pendulum_verlet": _sim_coupled_pendulum_verlet,
    "marcus_driving_force_sweep": _sim_marcus_driving_force_sweep,
    "protein_folding_chevron_sweep": _sim_protein_folding_chevron,
    "renal_clearance_washout_sim": _sim_renal_clearance_washout,
    "mantle_rayleigh_sweep": _sim_mantle_rayleigh_sweep,
    "crossed_eb_cycloid_sim": _sim_crossed_eb_cycloid,
    "relativistic_doppler_angle_sweep": _sim_relativistic_doppler_sweep,
    "debye_huckel_ionic_sweep": _sim_debye_huckel_ionic_sweep,
    "ion_channel_voltage_sweep": _sim_ion_channel_voltage_sweep,
    "davenport_co2_titration_sweep": _sim_davenport_co2_titration,
    "lithosphere_age_cooling_sweep": _sim_lithosphere_age_cooling,
    "induced_loop_entry_sim": _sim_induced_loop_entry,
    "gaussian_wavepacket_sweep": _sim_gaussian_wavepacket_sweep,
    "brownian_msd_diffusion_sim": _sim_brownian_msd_diffusion,
    "competitive_ic50_titration_sweep": _sim_competitive_ic50_titration,
    "guyton_venous_return_sweep": _sim_guyton_venous_return_sweep,
    "jeans_escape_temp_sweep": _sim_jeans_escape_temp_sweep,
}


def simulate_exam_system(
    system_id: str,
    *,
    duration_s: float | None = None,
    steps: int | None = None,
    sample_count: int = 0,
    **params: Any,
) -> dict[str, Any]:
    """Dispatch a generalized exam-science discrete simulation by system_id."""
    if system_id not in EXAM_SIM_CATALOG:
        raise ValueError(f"unknown system_id: {system_id}")
    kwargs = dict(params)
    kwargs["sample_count"] = sample_count
    if duration_s is not None:
        kwargs["duration_s"] = duration_s
    if steps is not None:
        kwargs["steps"] = steps
    return EXAM_SIM_CATALOG[system_id](**kwargs)
