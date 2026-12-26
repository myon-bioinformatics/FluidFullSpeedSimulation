"""Time-domain simulations for the 15-panel electromagnetic-induction chart.

The still Faraday acceptance (fluidlib/faraday_induction_sim.py) checks flux,
Faraday, Lenz signs, the moving bar, solenoid L and the open AC generator on
fixed grids. This module adds the time-domain / waveform / transient pieces of
the 15-panel chart "ELECTROMAGNETIC INDUCTION - 15 Relationships" that were
not simulated yet:

- simulate_rotating_rod: rod turning about one end, emf (1/2) B omega l^2,
  constant or linearly ramped omega, resistive load current, Lenz braking torque.
- simulate_loaded_ac_generator: Phi(t) = B A cos(omega t),
  eps(t) = N B A omega sin(omega t), resistive or series-RL load,
  X_L = 2 pi f L, impedance, phase lag, RK4 current against the closed form.
- simulate_solenoid_energy_cycle: L = mu0 N^2 A / l from geometry, then charge
  and discharge with U(t) = (1/2) L I(t)^2 and the Lenz self emf.
- simulate_mutual_induction_drive: primary RL switch-on, secondary open,
  eps2(t) = -M dI1/dt.
- simulate_ideal_transformer: V_s / V_p = N_s / N_p, I_p / I_s = N_s / N_p,
  reflected load and instantaneous power balance over whole cycles.

induction_panel_catalog maps all 15 panels to the module and symbol that
simulates each one. Closed forms owned by the vendored SSIS
faraday_induction_reference (flux, generator flux and emf, solenoid
inductance, inductor emf) are reused from it. Standard library only.
"""

from __future__ import annotations

import math
from typing import Any

from .observation_axis import numbered_observations
from .rk4 import rk4_step
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)
from .ssis_fresnel_afir_bind import load_ssis_reference


SOURCE_URL = "https://x.com/LogicNLab/status/2136650697198432372"

# Demonstration model values, not laboratory measurements.
DEFAULT_B_TESLA = 0.5
DEFAULT_ROD_LENGTH_M = 0.2
DEFAULT_OMEGA_RAD_S = 2.0 * math.pi
DEFAULT_AREA_M2 = 0.04
DEFAULT_TURNS = 8.0


def _ssis():
    return load_ssis_reference("faraday_induction")


def _grid(duration_s: float, steps: int, sample_count: int) -> tuple[float, int, int, float]:
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    return t_end, n_steps, n_samples, t_end / n_steps


def _pick(rows: list[dict[str, Any]], n_steps: int, n_samples: int) -> list[dict[str, Any]]:
    chosen = sample_indices(n_steps, n_samples)
    return numbered_observations([row for row in rows if row["step"] in chosen])


def simulate_rotating_rod(
    duration_s: float = 1.0,
    steps: int = 1000,
    *,
    b_tesla: float = DEFAULT_B_TESLA,
    length_m: float = DEFAULT_ROD_LENGTH_M,
    omega_rad_s: float = 20.0,
    alpha_rad_s2: float = 0.0,
    resistance_ohm: float = 1.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Rotating rod emf eps = (1/2) B omega(t) l^2 with omega(t) = omega0 + alpha t.

    The swept sector area is (1/2) l^2 theta, so the flux B (1/2) l^2 theta
    changes at B (1/2) l^2 omega. Each step checks the discrete flux change
    against the midpoint emf. A resistive load draws I = eps / R; the magnetic
    torque on that current, tau = -(1/2) B l^2 I, satisfies tau omega + eps I = 0
    (Lenz: the torque opposes the rotation).
    """
    t_end, n_steps, n_samples, dt = _grid(duration_s, steps, sample_count)
    b = validate_finite(b_tesla, "b_tesla")
    length = validate_finite(length_m, "length_m", positive=True)
    omega0 = validate_finite(omega_rad_s, "omega_rad_s")
    alpha = validate_finite(alpha_rad_s2, "alpha_rad_s2")
    r = validate_finite(resistance_ohm, "resistance_ohm", positive=True)

    half_bl2 = 0.5 * b * length * length
    rows: list[dict[str, Any]] = []
    for step in range(n_steps + 1):
        t = step * dt
        omega = omega0 + alpha * t
        theta = omega0 * t + 0.5 * alpha * t * t
        emf = half_bl2 * omega
        current = emf / r
        torque = -half_bl2 * current
        rows.append({
            "step": step,
            "time_s": t,
            "omega_rad_s": omega,
            "theta_rad": theta,
            "swept_flux_wb": half_bl2 * theta,
            "emf_v": emf,
            "current_a": current,
            "load_power_w": emf * current,
            "lenz_torque_nm": torque,
            "lenz_power_balance_w": torque * omega + emf * current,
        })

    swept_errors = []
    for step in range(1, n_steps + 1):
        dphi = rows[step]["swept_flux_wb"] - rows[step - 1]["swept_flux_wb"]
        midpoint_emf = 0.5 * (rows[step]["emf_v"] + rows[step - 1]["emf_v"])
        swept_errors.append(abs(dphi / dt - midpoint_emf) if dt > 0.0 else 0.0)

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "b_tesla": b,
        "length_m": length,
        "omega_rad_s": omega0,
        "alpha_rad_s2": alpha,
        "resistance_ohm": r,
        "initial_emf_v": rows[0]["emf_v"],
        "final_emf_v": rows[-1]["emf_v"],
        "final_current_a": rows[-1]["current_a"],
        "closed_form_emf_v": 0.5 * b * omega0 * length * length,
        "max_swept_flux_emf_error_v": max(swept_errors) if swept_errors else 0.0,
        "max_lenz_power_balance_w": max(abs(row["lenz_power_balance_w"]) for row in rows),
        "path": numbered_observations(rows),
        "samples": _pick(rows, n_steps, n_samples),
    }


def _rl_driven_current(
    emf_at,
    t: float,
    *,
    r: float,
    l: float,
    omega: float,
    i0: float,
) -> float:
    """Closed-form current of L dI/dt + R I = emf(t) for a sinusoidal emf."""
    if l == 0.0:
        return emf_at(t) / r
    if omega == 0.0:
        return i0 * math.exp(-r * t / l)
    x = omega * l
    z = math.hypot(r, x)
    e0 = emf_at(math.pi / (2.0 * omega))  # signed peak amplitude E0
    phi = math.atan2(x, r)

    def steady(s: float) -> float:
        return (e0 / z) * math.sin(omega * s - phi)

    return steady(t) + (i0 - steady(0.0)) * math.exp(-r * t / l)


def simulate_loaded_ac_generator(
    duration_s: float = 1.0,
    steps: int = 4000,
    *,
    n_turns: float = DEFAULT_TURNS,
    b_tesla: float = DEFAULT_B_TESLA,
    area_m2: float = DEFAULT_AREA_M2,
    omega_rad_s: float = DEFAULT_OMEGA_RAD_S,
    resistance_ohm: float = 10.0,
    inductance_h: float = 1.0,
    i0_a: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """AC generator Phi(t), eps(t) and the loaded current I(t), resistive or series RL.

    With L = 0 the load is resistive and I = eps / R in phase with eps.
    With L > 0 the current obeys L dI/dt + R I = eps(t), integrated by RK4 and
    compared with the closed form (steady sine plus decaying transient).
    X_L = |omega| L = 2 pi f L, Z = sqrt(R^2 + X_L^2), lag phi = atan2(omega L, R).
    """
    ref = _ssis()
    t_end, n_steps, n_samples, dt = _grid(duration_s, steps, sample_count)
    n = validate_finite(n_turns, "n_turns", positive=True)
    b = validate_finite(b_tesla, "b_tesla")
    area = validate_finite(area_m2, "area_m2", positive=True)
    omega = validate_finite(omega_rad_s, "omega_rad_s")
    r = validate_finite(resistance_ohm, "resistance_ohm", nonnegative=True)
    l = validate_finite(inductance_h, "inductance_h", nonnegative=True)
    i0 = validate_finite(i0_a, "i0_a")
    if r == 0.0 and l == 0.0:
        raise ValueError("resistance_ohm and inductance_h must not both be 0")
    if l == 0.0 and r == 0.0:  # pragma: no cover - guarded above
        raise ValueError("resistive load needs resistance_ohm > 0")

    def emf_at(t: float) -> float:
        return float(ref.ac_generator_emf(n, b, area, omega, t))

    x_l = abs(omega) * l
    z = math.hypot(r, omega * l)
    phi = math.atan2(omega * l, r) if z > 0.0 else 0.0
    e0 = n * b * area * omega

    current = i0
    rows: list[dict[str, Any]] = []
    max_err = 0.0
    max_resistive_err = 0.0
    energy_err = 0.0
    source_work = 0.0
    heat = 0.0

    def record(step: int, t: float, i: float) -> None:
        nonlocal max_err, max_resistive_err
        flux = float(ref.generator_flux(b, area, omega, t))
        emf = emf_at(t)
        exact = _rl_driven_current(emf_at, t, r=r, l=l, omega=omega, i0=i0)
        err = abs(i - exact)
        max_err = max(max_err, err)
        if l == 0.0:
            max_resistive_err = max(max_resistive_err, abs(i - emf / r))
        rows.append({
            "step": step,
            "time_s": t,
            "flux_wb": flux,
            "emf_v": emf,
            "current_a": i,
            "closed_form_current_a": exact,
            "current_error_a": err,
            "load_power_w": emf * i,
        })

    record(0, 0.0, current)
    for step in range(1, n_steps + 1):
        if l == 0.0:
            current = emf_at(step * dt) / r
        else:
            def rhs(t: float, s: tuple[float, ...]) -> tuple[float, float, float]:
                ci = s[0]
                return (emf_at(t) - r * ci) / l, emf_at(t) * ci, r * ci * ci

            current, source_work, heat = rk4_step(rhs, (step - 1) * dt, (current, source_work, heat), dt)
            stored = 0.5 * l * current * current - 0.5 * l * i0 * i0
            energy_err = max(energy_err, abs(stored + heat - source_work))
        record(step, step * dt, current)

    # Central-difference check of eps = -N dPhi/dt on interior grid points.
    fd_err = 0.0
    if dt > 0.0:
        for step in range(1, n_steps):
            dphi = (rows[step + 1]["flux_wb"] - rows[step - 1]["flux_wb"]) / (2.0 * dt)
            fd_err = max(fd_err, abs(float(ref.faraday_emf(n, dphi)) - rows[step]["emf_v"]))

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "n_turns": n,
        "b_tesla": b,
        "area_m2": area,
        "omega_rad_s": omega,
        "frequency_hz": abs(omega) / (2.0 * math.pi),
        "resistance_ohm": r,
        "inductance_h": l,
        "i0_a": i0,
        "emf_peak_v": abs(e0),
        "reactance_ohm": x_l,
        "impedance_ohm": z,
        "phase_lag_rad": phi,
        "steady_current_amplitude_a": abs(e0) / z if z > 0.0 else 0.0,
        "max_current_error_a": max_err,
        "max_resistive_ohm_law_error_a": max_resistive_err,
        "max_energy_balance_error_j": energy_err,
        "max_fd_emf_error_v": fd_err,
        "path": numbered_observations(rows),
        "samples": _pick(rows, n_steps, n_samples),
    }


def simulate_solenoid_energy_cycle(
    *,
    n_turns: float = 2000.0,
    area_m2: float = 1.0e-4,
    length_m: float = 0.10,
    resistance_ohm: float = 10.0,
    emf_v: float = 12.0,
    charge_duration_s: float = 0.005,
    discharge_duration_s: float = 0.005,
    steps: int = 2000,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Solenoid L from geometry, charged from a source and then discharged.

    Charge: source emf, I(0) = 0. Discharge: source removed (short through R),
    starting from the final charge current. Each phase is the existing RL
    transient RK4 (rl_transient_sim); U = (1/2) L I^2 and the self emf
    eps_L = -L dI/dt = R I - emf_source are recorded on the same grid.
    """
    from .rl_transient_sim import simulate_rl_transient

    ref = _ssis()
    n = validate_finite(n_turns, "n_turns", positive=True)
    area = validate_finite(area_m2, "area_m2", positive=True)
    length = validate_finite(length_m, "length_m", positive=True)
    r = validate_finite(resistance_ohm, "resistance_ohm", positive=True)
    emf = validate_finite(emf_v, "emf_v")
    t_charge = validate_finite(charge_duration_s, "charge_duration_s", nonnegative=True)
    t_discharge = validate_finite(discharge_duration_s, "discharge_duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    inductance = float(ref.solenoid_inductance(n, area, length))
    tau = inductance / r

    def phase(name: str, duration: float, source: float, start: float, offset: float):
        res = simulate_rl_transient(
            duration, n_steps, resistance_ohm=r, inductance_h=inductance,
            emf_v=source, i0_a=start, sample_count=n_steps + 1,
        )
        out = []
        for row in res["samples"]:
            t = row["time_s"]
            i = row["current_a"]
            di_dt = (source - r * i) / inductance
            out.append({
                "phase": name,
                "time_s": offset + t,
                "current_a": i,
                "closed_form_current_a": source / r + (start - source / r) * math.exp(-t / tau),
                "magnetic_energy_j": 0.5 * inductance * i * i,
                "inductor_energy_j": row["inductor_energy_j"],
                "self_emf_v": float(ref.inductor_emf(inductance, di_dt)),
                "di_dt_a_s": di_dt,
            })
        return res, out

    charge, charge_rows = phase("charge", t_charge, emf, 0.0, 0.0)
    i_switch = charge_rows[-1]["current_a"]
    discharge, discharge_rows = phase("discharge", t_discharge, 0.0, i_switch, t_charge)
    rows = charge_rows + discharge_rows[1:]
    for index, row in enumerate(rows):
        row["step"] = index

    current_err = max(abs(row["current_a"] - row["closed_form_current_a"]) for row in rows)
    energy_err = max(
        abs(row["magnetic_energy_j"] - 0.5 * inductance * row["closed_form_current_a"] ** 2)
        for row in rows
    )
    stored_err = max(abs(row["magnetic_energy_j"] - row["inductor_energy_j"]) for row in rows)
    u_switch = 0.5 * inductance * i_switch * i_switch
    u_final = rows[-1]["magnetic_energy_j"]
    return {
        "n_turns": n,
        "area_m2": area,
        "length_m": length,
        "resistance_ohm": r,
        "emf_v": emf,
        "inductance_h": inductance,
        "time_constant_s": tau,
        "steps_per_phase": n_steps,
        "switch_current_a": i_switch,
        "switch_energy_j": u_switch,
        "final_current_a": rows[-1]["current_a"],
        "final_energy_j": u_final,
        "charge_energy_balance_error_j": charge["max_energy_error_j"],
        "discharge_energy_balance_error_j": discharge["max_energy_error_j"],
        "discharge_heat_j": discharge["joule_heat_j"],
        "discharge_heat_vs_released_energy_j": abs(discharge["joule_heat_j"] - (u_switch - u_final)),
        "max_current_error_a": current_err,
        "max_energy_error_vs_closed_form_j": energy_err,
        "max_stored_energy_mismatch_j": stored_err,
        "charge_self_emf_opposes": (
            all(row["self_emf_v"] * emf <= 0.0 for row in charge_rows) if emf != 0.0 else True
        ),
        "discharge_self_emf_sustains": all(
            row["self_emf_v"] * i_switch >= 0.0 for row in discharge_rows
        ),
        "path": numbered_observations(rows),
        "samples": _pick(rows, len(rows) - 1, n_samples),
    }


def simulate_mutual_induction_drive(
    duration_s: float = 0.2,
    steps: int = 1000,
    *,
    primary_resistance_ohm: float = 10.0,
    primary_inductance_h: float = 0.5,
    mutual_m_h: float = 0.2,
    emf_v: float = 12.0,
    i1_0_a: float = 0.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Primary RL switch-on with an open secondary: eps2(t) = -M dI1/dt.

    dI1/dt comes from the primary equation (emf - R I1) / L1 at each RK4 state,
    so no finite difference is needed. The secondary is open, so it draws no
    current and does not load the primary. M is bounded by M <= L1 (equal
    primary and secondary self-inductance, coupling k <= 1).
    """
    t_end, n_steps, n_samples, dt = _grid(duration_s, steps, sample_count)
    r = validate_finite(primary_resistance_ohm, "primary_resistance_ohm", positive=True)
    l1 = validate_finite(primary_inductance_h, "primary_inductance_h", positive=True)
    m = validate_finite(mutual_m_h, "mutual_m_h", nonnegative=True)
    if m > l1:
        raise ValueError("mutual_m_h must be <= primary_inductance_h")
    emf = validate_finite(emf_v, "emf_v")
    i10 = validate_finite(i1_0_a, "i1_0_a")
    tau = l1 / r

    def closed(t: float) -> float:
        return emf / r + (i10 - emf / r) * math.exp(-t / tau)

    i1 = i10
    rows: list[dict[str, Any]] = []
    max_i_err = 0.0
    max_e_err = 0.0

    def record(step: int, t: float, i: float) -> None:
        nonlocal max_i_err, max_e_err
        di_dt = (emf - r * i) / l1
        eps2 = -m * di_dt
        exact_eps2 = -m * (emf - r * i10) / l1 * math.exp(-t / tau)
        max_i_err = max(max_i_err, abs(i - closed(t)))
        max_e_err = max(max_e_err, abs(eps2 - exact_eps2))
        rows.append({
            "step": step,
            "time_s": t,
            "primary_current_a": i,
            "primary_di_dt_a_s": di_dt,
            "secondary_emf_v": eps2,
            "closed_form_secondary_emf_v": exact_eps2,
        })

    record(0, 0.0, i1)
    for step in range(1, n_steps + 1):
        (i1,) = rk4_step(lambda _t, s: ((emf - r * s[0]) / l1,), (step - 1) * dt, (i1,), dt)
        record(step, step * dt, i1)

    return {
        "duration_s": t_end,
        "steps": n_steps,
        "primary_resistance_ohm": r,
        "primary_inductance_h": l1,
        "mutual_m_h": m,
        "emf_v": emf,
        "initial_secondary_emf_v": rows[0]["secondary_emf_v"],
        "final_secondary_emf_v": rows[-1]["secondary_emf_v"],
        "max_primary_current_error_a": max_i_err,
        "max_secondary_emf_error_v": max_e_err,
        "path": numbered_observations(rows),
        "samples": _pick(rows, n_steps, n_samples),
    }


def simulate_ideal_transformer(
    *,
    primary_turns: float = 100.0,
    secondary_turns: float = 200.0,
    primary_peak_v: float = 10.0,
    frequency_hz: float = 50.0,
    load_resistance_ohm: float = 20.0,
    cycles: float = 2.0,
    steps_per_cycle: int = 360,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Ideal transformer waveforms with a resistive secondary load.

    V_p(t) = V_peak sin(2 pi f t), V_s = a V_p, I_s = V_s / R, I_p = a I_s with
    a = N_s / N_p. The primary sees the reflected load R / a^2, and the
    instantaneous powers V_p I_p and V_s I_s are equal. With f = 0 the sine
    drive is zero everywhere (an ideal transformer does not pass DC).
    """
    n_per_cycle = validate_positive_int(steps_per_cycle, "steps_per_cycle")
    if n_per_cycle < 4:
        raise ValueError("steps_per_cycle must be at least 4")
    cyc = validate_finite(cycles, "cycles", positive=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    n_p = validate_finite(primary_turns, "primary_turns", positive=True)
    n_s = validate_finite(secondary_turns, "secondary_turns", positive=True)
    v_peak = validate_finite(primary_peak_v, "primary_peak_v")
    f = validate_finite(frequency_hz, "frequency_hz", nonnegative=True)
    r_load = validate_finite(load_resistance_ohm, "load_resistance_ohm", positive=True)

    n_steps = max(1, int(round(cyc * n_per_cycle)))
    dt = cyc / (f * n_steps) if f > 0.0 else 0.0
    a = n_s / n_p
    r_reflected = r_load / (a * a)
    omega = 2.0 * math.pi * f

    rows: list[dict[str, Any]] = []
    ratio_err = 0.0
    current_ratio_err = 0.0
    power_err = 0.0
    reflected_err = 0.0
    sum_p = 0.0
    sum_s = 0.0
    for step in range(n_steps + 1):
        t = step * dt
        v_p = v_peak * math.sin(omega * t)
        v_s = a * v_p
        i_s = v_s / r_load
        i_p = a * i_s
        p_p = v_p * i_p
        p_s = v_s * i_s
        if v_p != 0.0:
            ratio_err = max(ratio_err, abs(v_s / v_p - a))
            reflected_err = max(reflected_err, abs(v_p / i_p - r_reflected))
        if i_s != 0.0:
            current_ratio_err = max(current_ratio_err, abs(i_p / i_s - a))
        power_err = max(power_err, abs(p_p - p_s))
        sum_p += p_p
        sum_s += p_s
        rows.append({
            "step": step,
            "time_s": t,
            "primary_voltage_v": v_p,
            "secondary_voltage_v": v_s,
            "primary_current_a": i_p,
            "secondary_current_a": i_s,
            "primary_power_w": p_p,
            "secondary_power_w": p_s,
        })

    return {
        "primary_turns": n_p,
        "secondary_turns": n_s,
        "turns_ratio": a,
        "primary_peak_v": v_peak,
        "secondary_peak_v": a * v_peak,
        "frequency_hz": f,
        "load_resistance_ohm": r_load,
        "reflected_resistance_ohm": r_reflected,
        "cycles": cyc,
        "steps": n_steps,
        "mean_primary_power_w": sum_p / (n_steps + 1),
        "mean_secondary_power_w": sum_s / (n_steps + 1),
        "max_voltage_ratio_error": ratio_err,
        "max_current_ratio_error": current_ratio_err,
        "max_reflected_load_error_ohm": reflected_err,
        "max_power_balance_error_w": power_err,
        "path": numbered_observations(rows),
        "samples": _pick(rows, n_steps, n_samples),
    }


INDUCTION_PANELS: tuple[dict[str, Any], ...] = (
    {"panel": 1, "relation": "Magnetic Flux: Phi = B A cos theta", "status": "existing",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (theta_grid)",)},
    {"panel": 2, "relation": "Faraday's Law: eps = -N dPhi/dt", "status": "existing",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (fd_emf_v)",)},
    {"panel": 3, "relation": "Lenz's Law: opposes flux change", "status": "existing+extended",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (lenz_sign)",
               "fluidlib/em_induction_panels_sim.py:simulate_rotating_rod (lenz_torque_nm)",
               "fluidlib/em_induction_panels_sim.py:simulate_solenoid_energy_cycle (self_emf_v)")},
    {"panel": 4, "relation": "Motional EMF: eps = B l v", "status": "existing",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (bar_path)",
               "fluidlib/conductor_rail_sim.py:simulate_conductor_rail_capacitor")},
    {"panel": 5, "relation": "Rotating rod: eps = (1/2) B omega l^2", "status": "new",
     "where": ("fluidlib/em_induction_panels_sim.py:simulate_rotating_rod",)},
    {"panel": 6, "relation": "Rotating Coil Flux: Phi = B A cos(omega t)", "status": "existing+extended",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (path flux_wb)",
               "fluidlib/em_induction_panels_sim.py:simulate_loaded_ac_generator (flux_wb)")},
    {"panel": 7, "relation": "AC Generator: eps = N B A omega sin(omega t)", "status": "existing+extended",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (analytic_emf_v)",
               "fluidlib/em_induction_panels_sim.py:simulate_loaded_ac_generator (emf_v)")},
    {"panel": 8, "relation": "Induced Current: I = eps / R", "status": "new",
     "where": ("fluidlib/em_induction_panels_sim.py:simulate_loaded_ac_generator (inductance_h=0)",
               "fluidlib/em_induction_panels_sim.py:simulate_rotating_rod (current_a)")},
    {"panel": 9, "relation": "Self-Induction: eps = -L dI/dt", "status": "existing+extended",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (self_emf_v)",
               "fluidlib/rl_transient_sim.py:simulate_rl_transient",
               "fluidlib/em_induction_panels_sim.py:simulate_solenoid_energy_cycle (self_emf_v)")},
    {"panel": 10, "relation": "Mutual Induction: eps2 = -M dI1/dt", "status": "new",
     "where": ("fluidlib/em_induction_panels_sim.py:simulate_mutual_induction_drive",
               "fluidlib/mutual_inductance_sim.py:simulate_mutual_inductance_lc (coupled LC currents)")},
    {"panel": 11, "relation": "Solenoid Inductance: L = mu N^2 A / l", "status": "existing+extended",
     "where": ("fluidlib/faraday_induction_sim.py:simulate_faraday_induction (inductance_h)",
               "fluidlib/em_induction_panels_sim.py:simulate_solenoid_energy_cycle (inductance_h)")},
    {"panel": 12, "relation": "Magnetic Energy: U = (1/2) L I^2", "status": "existing+extended",
     "where": ("fluidlib/rl_transient_sim.py:simulate_rl_transient (inductor_energy_j)",
               "fluidlib/em_induction_panels_sim.py:simulate_solenoid_energy_cycle (magnetic_energy_j)")},
    {"panel": 13, "relation": "Ideal Transformer: V_s / V_p = N_s / N_p", "status": "new",
     "where": ("fluidlib/em_induction_panels_sim.py:simulate_ideal_transformer",
               "fluidlib/ac_transmission.py:simulate_ac_transmission (step_up_ratio line loss)")},
    {"panel": 14, "relation": "Eddy Currents: circulating induced currents", "status": "existing",
     "where": ("fluidlib/eddy_brake_sim.py:simulate_eddy_brake",)},
    {"panel": 15, "relation": "Inductive Reactance: X_L = 2 pi f L", "status": "new",
     "where": ("fluidlib/em_induction_panels_sim.py:simulate_loaded_ac_generator (reactance_ohm)",)},
)


def induction_panel_catalog() -> list[dict[str, Any]]:
    """All 15 chart panels with the module and symbol that simulates each."""
    return [dict(row, where=list(row["where"])) for row in INDUCTION_PANELS]
