"""Canonical owner: SciSeqInfSuites ``ssislib/rutherford_scattering_reference.py`` (vendored with local ``_finite`` for FFSS; pin de8f474cbc22).

Independent Rutherford scattering closed-form reference (stdlib only).

Coulomb hyperbolic-orbit kinematics for α on Au (gold-foil story):
tan(θ/2) = k q_α q_Au / (2 b KE) and N(θ) ∝ 1 / sin⁴(θ/2).

Particle time-stepping / Monte Carlo belongs in FluidFullSpeedSimulation;
pure trig identities belong in Aoi. This module exposes analytic angle,
differential cross section, and relative yield for acceptance.
"""

from __future__ import annotations

import math


def _finite(value, name, *, positive=False, nonnegative=False):
    if type(value) not in (int, float):
        raise ValueError(f"{name} must be a finite real number")
    try:
        value = float(value)
    except OverflowError as error:
        raise ValueError(f"{name} must be a finite real number") from error
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite real number")
    if (positive and value <= 0) or (nonnegative and value < 0):
        raise ValueError(f"{name} is out of range")
    return value



# Didactic Coulomb defaults (charge units absorb into k when desired).
DEFAULT_K = 1.0
DEFAULT_Q_ALPHA = 2.0
DEFAULT_Q_AU = 79.0
DEFAULT_KE_J = 1.0


def _coulomb_strength(
    *,
    k: float,
    q_alpha: float,
    q_au: float,
) -> float:
    kk = _finite(k, "k", positive=True)
    qa = _finite(q_alpha, "q_alpha")
    qn = _finite(q_au, "q_au")
    strength = kk * qa * qn
    if strength <= 0.0:
        raise ValueError("k * q_alpha * q_au must be positive (repulsive)")
    return strength


def rutherford_scattering_angle(
    *,
    k_c: float = 1.0,
    mass_kg: float = 1.0,
    v_inf_mps: float = 2.0,
    impact_param_m: float = 0.5,
) -> dict[str, float]:
    """Return exact scattering angle, eccentricity, and distance of closest approach.

    Legacy energy form: tan(θ/2) = (k_c / (m v_∞²)) / b with KE = ½ m v_∞².
    Prefer ``scattering_angle_from_impact_parameter`` for the foil-equation API.
    """
    k = _finite(k_c, "k_c", positive=True)
    m = _finite(mass_kg, "mass_kg", positive=True)
    v_inf = _finite(v_inf_mps, "v_inf_mps", positive=True)
    b = _finite(impact_param_m, "impact_param_m", positive=True)

    d_half = k / (m * v_inf * v_inf)
    theta = 2.0 * math.atan2(d_half, b)
    r_hyp = math.hypot(d_half, b)
    eccentricity = r_hyp / d_half
    r_min = d_half + r_hyp

    return {
        "scattering_angle_rad": theta,
        "eccentricity": eccentricity,
        "r_closest_m": r_min,
        "angular_momentum_z_kg_m2_s": -m * v_inf * b,
        "energy_j": 0.5 * m * v_inf * v_inf,
    }


def scattering_angle_from_impact_parameter(
    impact_param_m: float,
    *,
    kinetic_energy_j: float = DEFAULT_KE_J,
    k: float = DEFAULT_K,
    q_alpha: float = DEFAULT_Q_ALPHA,
    q_au: float = DEFAULT_Q_AU,
) -> dict[str, float]:
    """Return θ from impact parameter via tan(θ/2) = k q_α q_Au / (2 b KE)."""
    b = _finite(impact_param_m, "impact_param_m", positive=True)
    ke = _finite(kinetic_energy_j, "kinetic_energy_j", positive=True)
    strength = _coulomb_strength(k=k, q_alpha=q_alpha, q_au=q_au)
    # tan(θ/2) = strength / (2 b KE)
    half_arg = strength / (2.0 * b * ke)
    theta = 2.0 * math.atan(half_arg)
    # Head-on distance of closest approach d = strength / KE.
    d_closest = strength / ke
    return {
        "impact_param_m": b,
        "scattering_angle_rad": theta,
        "scattering_angle_deg": math.degrees(theta),
        "kinetic_energy_j": ke,
        "coulomb_strength": strength,
        "head_on_closest_m": d_closest,
        "tan_half_angle": half_arg,
    }


def differential_cross_section(
    theta_rad: float,
    *,
    kinetic_energy_j: float = DEFAULT_KE_J,
    k: float = DEFAULT_K,
    q_alpha: float = DEFAULT_Q_ALPHA,
    q_au: float = DEFAULT_Q_AU,
) -> dict[str, float]:
    """Return Rutherford dσ/dΩ = (d/4)² / sin⁴(θ/2) with d = k q_α q_Au / KE.

    ``theta_rad`` must lie in (0, π). The singular forward peak at θ→0 is
    rejected (callers should bin away from exact zero).
    """
    theta = _finite(theta_rad, "theta_rad", positive=True)
    if theta >= math.pi:
        raise ValueError("theta_rad must lie in (0, π)")
    ke = _finite(kinetic_energy_j, "kinetic_energy_j", positive=True)
    strength = _coulomb_strength(k=k, q_alpha=q_alpha, q_au=q_au)
    d = strength / ke
    s = math.sin(0.5 * theta)
    if abs(s) < 1e-15:
        raise ValueError("theta_rad too near 0 for Rutherford cross section")
    dsigma = (0.25 * d / (s * s)) ** 2
    return {
        "theta_rad": theta,
        "differential_cross_section_m2_per_sr": dsigma,
        "head_on_closest_m": d,
        "kinetic_energy_j": ke,
    }


def relative_yield(
    theta_rad: float,
    *,
    reference_theta_rad: float = math.pi / 6.0,
    kinetic_energy_j: float = DEFAULT_KE_J,
    k: float = DEFAULT_K,
    q_alpha: float = DEFAULT_Q_ALPHA,
    q_au: float = DEFAULT_Q_AU,
) -> dict[str, float]:
    """Return N(θ)/N(θ_ref) from Rutherford's law N ∝ 1 / sin⁴(θ/2).

    Absolute flux and detector solid angle cancel; KE enters only through
    kinematics elsewhere. ``kinetic_energy_j`` is accepted for API symmetry
    with ``differential_cross_section`` but does not scale the ratio.
    """
    theta = _finite(theta_rad, "theta_rad", positive=True)
    theta_ref = _finite(reference_theta_rad, "reference_theta_rad", positive=True)
    if theta >= math.pi or theta_ref >= math.pi:
        raise ValueError("angles must lie in (0, π)")
    # Touch KE / charges so invalid inputs still raise consistently.
    _finite(kinetic_energy_j, "kinetic_energy_j", positive=True)
    _coulomb_strength(k=k, q_alpha=q_alpha, q_au=q_au)
    s = math.sin(0.5 * theta)
    s_ref = math.sin(0.5 * theta_ref)
    if abs(s) < 1e-15 or abs(s_ref) < 1e-15:
        raise ValueError("angles too near 0 for relative yield")
    # N ∝ 1/sin⁴(θ/2) ⇒ ratio = [sin(θ_ref/2) / sin(θ/2)]⁴
    ratio = (s_ref / s) ** 4
    return {
        "theta_rad": theta,
        "reference_theta_rad": theta_ref,
        "relative_yield": ratio,
        "sin4_half_theta": s**4,
    }


def forward_dominance(
    *,
    forward_theta_rad: float = math.radians(10.0),
    backward_theta_rad: float = math.radians(120.0),
    kinetic_energy_j: float = DEFAULT_KE_J,
    k: float = DEFAULT_K,
    q_alpha: float = DEFAULT_Q_ALPHA,
    q_au: float = DEFAULT_Q_AU,
) -> dict[str, float]:
    """Return forward/backward yield ratio and acceptance flag for fixed KE.

    Gold-foil story: mostly-forward dominance — N(forward) ≫ N(backward).
    """
    fwd = relative_yield(
        forward_theta_rad,
        reference_theta_rad=backward_theta_rad,
        kinetic_energy_j=kinetic_energy_j,
        k=k,
        q_alpha=q_alpha,
        q_au=q_au,
    )
    ratio = fwd["relative_yield"]
    return {
        "forward_theta_rad": float(forward_theta_rad),
        "backward_theta_rad": float(backward_theta_rad),
        "forward_over_backward_yield": ratio,
        "mostly_forward": float(ratio > 1.0),
    }
