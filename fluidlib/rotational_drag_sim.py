"""Discrete rigid-rotor linear-drag integration (still samples, no animation).

Integrates ``I dω/dt = -b ω`` and accepts:
- b = 0: ω and energy stay constant within a stated tolerance
- b > 0: energy decreases
- discrete energy stays close to ``E0 exp(-2 (b/I) t)``

Strong wind is not the vacuum limit. The golden spiral does not stop the
decay. Closed forms stay in the vendored SSIS reference.
``damped_driven_oscillator_sim``, ``spin_precession_sim``, and
``rotation_line_mechanisms_sim`` are different models and are not reused.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_positive_int,
)
from .ssis_fresnel_afir_bind import load_ssis_reference, ssis_vendor_path

DEFAULT_INERTIA = 1.0
DEFAULT_OMEGA0 = 10.0
DEFAULT_DURATION = 4.0
DEFAULT_STEPS = 2000
DEFAULT_POSITIVE_DRAG = 0.2
DEFAULT_STRONG_WIND_DRAG = 1.0
DEFAULT_ZERO_DRAG_TOL = 1e-12
DEFAULT_ENERGY_REL_TOL = 1e-8


def _ssis():
    return load_ssis_reference("rigid_rotor_linear_drag")


def _rk4_omega(omega: float, dt: float, drag_b: float, inertia: float) -> float:
    def deriv(value: float) -> float:
        return -(drag_b / inertia) * value

    k1 = deriv(omega)
    k2 = deriv(omega + 0.5 * dt * k1)
    k3 = deriv(omega + 0.5 * dt * k2)
    k4 = deriv(omega + dt * k3)
    return omega + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def simulate_rotational_drag(
    *,
    inertia_kg_m2: float = DEFAULT_INERTIA,
    drag_b: float = DEFAULT_POSITIVE_DRAG,
    omega0_rad_s: float = DEFAULT_OMEGA0,
    duration_s: float = DEFAULT_DURATION,
    steps: int = DEFAULT_STEPS,
    sample_count: int = 41,
) -> dict[str, Any]:
    """RK4 integration of ``I dω/dt = -b ω`` against the SSIS closed form."""
    ref = _ssis()
    inertia = validate_finite(inertia_kg_m2, "inertia_kg_m2", positive=True)
    drag = validate_finite(drag_b, "drag_b", nonnegative=True)
    omega0 = validate_finite(omega0_rad_s, "omega0_rad_s")
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_positive_int(sample_count, "sample_count")
    if n_steps < 10:
        raise ValueError("steps must be at least 10")
    if n_samples < 2:
        raise ValueError("sample_count must be at least 2")
    if n_samples > n_steps + 1:
        raise ValueError("sample_count cannot exceed steps + 1")

    facts = ref.rigid_rotor_linear_drag_facts()
    dt = t_end / n_steps
    omega = omega0
    energy0 = 0.5 * inertia * omega0 * omega0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    max_omega_abs_err = 0.0
    max_energy_rel_err = 0.0
    max_zero_omega_abs = 0.0
    max_zero_energy_abs = 0.0
    energy_decreased = False
    min_energy = energy0

    def _record(step: int, current_omega: float) -> None:
        nonlocal max_omega_abs_err, max_energy_rel_err
        nonlocal max_zero_omega_abs, max_zero_energy_abs
        nonlocal energy_decreased, min_energy
        time_s = step * dt
        energy = 0.5 * inertia * current_omega * current_omega
        closed = ref.rigid_rotor_linear_drag_state(
            time_s,
            inertia_kg_m2=inertia,
            drag_b=drag,
            omega0_rad_s=omega0,
        )
        omega_err = abs(current_omega - closed["omega_rad_s"])
        energy_closed = closed["kinetic_energy_j"]
        energy_rel = (
            0.0 if energy_closed == 0.0 else abs(energy - energy_closed) / abs(energy_closed)
        )
        max_omega_abs_err = max(max_omega_abs_err, omega_err)
        max_energy_rel_err = max(max_energy_rel_err, energy_rel)
        if drag == 0.0:
            max_zero_omega_abs = max(max_zero_omega_abs, abs(current_omega - omega0))
            max_zero_energy_abs = max(max_zero_energy_abs, abs(energy - energy0))
        if energy < min_energy - 0.0:
            min_energy = energy
        if energy < energy0:
            energy_decreased = True
        if step in sample_idx:
            samples.append({
                "time_s": time_s,
                "omega_rad_s": current_omega,
                "kinetic_energy_j": energy,
                "closed_omega_rad_s": closed["omega_rad_s"],
                "closed_energy_j": energy_closed,
            })

    _record(0, omega)
    for step in range(1, n_steps + 1):
        omega = _rk4_omega(omega, dt, drag, inertia)
        _record(step, omega)

    zero_drag_constant = (
        drag == 0.0
        and max_zero_omega_abs <= DEFAULT_ZERO_DRAG_TOL
        and max_zero_energy_abs <= DEFAULT_ZERO_DRAG_TOL
    )
    positive_drag_decayed = drag > 0.0 and energy_decreased and samples[-1]["kinetic_energy_j"] < energy0
    energy_matches_closed = max_energy_rel_err < DEFAULT_ENERGY_REL_TOL
    return {
        "inertia_kg_m2": inertia,
        "drag_b": drag,
        "omega0_rad_s": omega0,
        "duration_s": t_end,
        "steps": n_steps,
        "dt": dt,
        "energy0_j": energy0,
        "samples": numbered_observations(samples),
        "final_omega_rad_s": samples[-1]["omega_rad_s"],
        "final_energy_j": samples[-1]["kinetic_energy_j"],
        "max_omega_abs_err": max_omega_abs_err,
        "max_energy_rel_err": max_energy_rel_err,
        "max_zero_omega_abs": max_zero_omega_abs,
        "max_zero_energy_abs": max_zero_energy_abs,
        "zero_drag_constant": zero_drag_constant,
        "positive_drag_decayed": positive_drag_decayed,
        "energy_matches_closed": energy_matches_closed,
        "vacuum_limit": drag == 0.0,
        "strong_wind_is_vacuum_limit": facts["strong_wind_is_vacuum_limit"],
        "golden_ratio_in_drag_law": facts["golden_ratio_in_drag_law"],
        "golden_spin_conserves_energy": facts["golden_spin_conserves_energy"],
        "golden_spiral_stops_decay": False,
        "ode": facts["ode"],
        "energy_closed_form": facts["energy_closed_form"],
        "animation_played": False,
        "vendor_path": str(ssis_vendor_path("rigid_rotor_linear_drag_reference")),
        "zero_drag_tol": DEFAULT_ZERO_DRAG_TOL,
        "energy_rel_tol": DEFAULT_ENERGY_REL_TOL,
    }


def simulate_zero_and_positive_drag() -> dict[str, Any]:
    """Zero-drag vacuum still and a positive-drag still. Strong wind is not vacuum."""
    vacuum = simulate_rotational_drag(drag_b=0.0)
    positive = simulate_rotational_drag(drag_b=DEFAULT_POSITIVE_DRAG)
    strong = simulate_rotational_drag(drag_b=DEFAULT_STRONG_WIND_DRAG)
    return {
        "vacuum": vacuum,
        "positive": positive,
        "strong_wind": strong,
        "vacuum_accepted": vacuum["zero_drag_constant"] and vacuum["energy_matches_closed"],
        "positive_accepted": (
            positive["positive_drag_decayed"] and positive["energy_matches_closed"]
        ),
        "strong_wind_decayed": strong["positive_drag_decayed"],
        "strong_wind_is_vacuum_limit": False,
        "golden_spiral_stops_decay": False,
        "animation_played": False,
    }


def energy_spatial_record(
    res: dict[str, Any],
    *,
    title: str,
) -> dict[str, Any]:
    """Still kinetic energy versus time."""
    points = [(row["time_s"], row["kinetic_energy_j"]) for row in res["samples"]]
    if len(points) < 2:
        raise ValueError("energy still needs at least two samples")
    return {
        "title": title,
        "x_title": "t",
        "y_title": "E(t)",
        "anchors": {
            "始め": points[0],
            "終わり": points[-1],
        },
        "elements": [{"type": "polyline", "name": "energy", "points": points}],
    }
