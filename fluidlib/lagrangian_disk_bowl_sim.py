"""Discrete RK4 acceptance for the spring-bowl + rim-angle Lagrangian.

Integrates the nonlinear 2-DOF equations and accepts energy conservation plus
small-oscillation agreement with the SSIS closed-form modal frequencies.
Stationary-action math propositions belong in Aoi.
"""

from __future__ import annotations

import math
from typing import Any

from fluidlib.exam_science_common import EXAM_GRAVITY_MPS2
from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference


def _ssis():
    return load_ssis_reference("lagrangian_disk_bowl")


def simulate_lagrangian_disk_bowl(
    duration_s: float = 2.0,
    steps: int = 4000,
    *,
    bowl_mass_kg: float = 1.0,
    rim_mass_kg: float = 0.2,
    radius_m: float = 0.15,
    spring_k_n_m: float = 80.0,
    g_mps2: float = EXAM_GRAVITY_MPS2,
    amp_x_m: float = 0.01,
    amp_phi_rad: float = 0.05,
    sample_count: int = 0,
) -> dict[str, Any]:
    """RK4 integrate nonlinear EL equations from a small-oscillation IC."""
    t_end = validate_finite(duration_s, "duration_s", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    m_b = validate_finite(bowl_mass_kg, "bowl_mass_kg", positive=True)
    m_r = validate_finite(rim_mass_kg, "rim_mass_kg", positive=True)
    r = validate_finite(radius_m, "radius_m", positive=True)
    k = validate_finite(spring_k_n_m, "spring_k_n_m", positive=True)
    g = validate_finite(g_mps2, "g_mps2", positive=True)
    ax = validate_finite(amp_x_m, "amp_x_m", nonnegative=True)
    ap = validate_finite(amp_phi_rad, "amp_phi_rad", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")

    ref = _ssis()
    freqs = ref.small_oscillation_freqs(
        bowl_mass_kg=m_b,
        rim_mass_kg=m_r,
        radius_m=r,
        spring_k_n_m=k,
        g_mps2=g,
    )
    x_eq = freqs["x_eq_m"]
    # IC at t=0 of manufactured modal solution.
    x = x_eq + ax
    xd = 0.0
    phi = ap
    pd = 0.0
    dt = t_end / n_steps if n_steps else 0.0

    def _acc(sx: float, sphi: float, sxd: float, spd: float) -> tuple[float, float]:
        # Exact EL for L from kinetic_potential (derived).
        # Generalized mass matrix:
        # x: (m_b+m_r) ẍ + m_r R sinφ φ̈ + m_r R cosφ φ̇² + k x + (m_b+m_r)g = 0
        # φ: m_r R² φ̈ + m_r R sinφ ẍ − m_r g R sinφ = 0
        sin_p = math.sin(sphi)
        cos_p = math.cos(sphi)
        # EL from T = ½(M_b+m_r)ẋ² + m_r R sinφ ẋ φ̇ + ½ m_r R² φ̇²,
        # V = ½ k x² + (M_b+m_r) g x − m_r g R cosφ:
        #   (M_b+m_r) ẍ + m_r R sinφ φ̈ + m_r R cosφ φ̇² + k x + (M_b+m_r)g = 0
        #   m_r R sinφ ẍ + m_r R² φ̈ + m_r g R sinφ = 0
        m11 = m_b + m_r
        m12 = m_r * r * sin_p
        m21 = m_r * r * sin_p
        m22 = m_r * r * r
        rhs1 = -m_r * r * cos_p * spd * spd - k * sx - (m_b + m_r) * g
        rhs2 = -m_r * g * r * sin_p
        det = m11 * m22 - m12 * m21
        if abs(det) < 1e-18:
            raise ValueError("singular mass matrix")
        xdd = (rhs1 * m22 - m12 * rhs2) / det
        pdd = (m11 * rhs2 - m21 * rhs1) / det
        return xdd, pdd

    def _energy(sx: float, sphi: float, sxd: float, spd: float) -> float:
        return ref.kinetic_potential(
            sx,
            sphi,
            sxd,
            spd,
            bowl_mass_kg=m_b,
            rim_mass_kg=m_r,
            radius_m=r,
            spring_k_n_m=k,
            g_mps2=g,
        )["energy_j"]

    e0 = _energy(x, phi, xd, pd)
    max_energy_error = 0.0
    sample_idx = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    if 0 in sample_idx:
        samples.append(
            {
                "time_s": 0.0,
                "x_m": x,
                "phi_rad": phi,
                "energy_j": e0,
            }
        )

    for step in range(1, n_steps + 1):
        x, phi, xd, pd = rk4_step(lambda _t, s: (s[2], s[3], *_acc(*s)), (step - 1) * dt, (x, phi, xd, pd), dt)
        e = _energy(x, phi, xd, pd)
        max_energy_error = max(max_energy_error, abs(e - e0))
        if step in sample_idx:
            samples.append(
                {
                    "time_s": step * dt,
                    "x_m": x,
                    "phi_rad": phi,
                    "energy_j": e,
                }
            )

    # Estimate periods from zero-crossing of (x−x_eq) and φ in the first half.
    # Fallback: compare final state to manufactured modal at t_end.
    modal_end = ref.manufactured_modal_state(
        t_end,
        amp_x_m=ax,
        amp_phi_rad=ap,
        bowl_mass_kg=m_b,
        rim_mass_kg=m_r,
        radius_m=r,
        spring_k_n_m=k,
        g_mps2=g,
    )
    return {
        "duration_s": t_end,
        "steps": n_steps,
        "final_x_m": x,
        "final_phi_rad": phi,
        "energy_0_j": e0,
        "energy_final_j": e,
        "max_energy_error_j": max_energy_error,
        "omega_x_rad_s": freqs["omega_x_rad_s"],
        "omega_phi_rad_s": freqs["omega_phi_rad_s"],
        "modal_x_error": abs(x - modal_end["x_m"]),
        "modal_phi_error": abs(phi - modal_end["phi_rad"]),
        "el_x_residual_ref": abs(modal_end["el_x_residual"]),
        "el_phi_residual_ref": abs(modal_end["el_phi_residual"]),
        "samples": numbered_observations(samples),
        "x_eq_m": x_eq,
    }
