"""Independent Lagrangian disk-in-spring-bowl closed-form reference (stdlib only).

Two-DOF model: vertical bowl bounce x on a spring, rim swing angle φ.
Provides L = T − V, Euler–Lagrange residual checks on a manufactured modal
solution, and energy E = T + V. Discrete RK4 acceptance belongs in FFSS;
stationary-action math propositions belong in Aoi.

Canonical owner: SciSeqInfSuites ``ssislib/lagrangian_disk_bowl_reference.py``.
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


def _params(
    *,
    bowl_mass_kg: float,
    rim_mass_kg: float,
    radius_m: float,
    spring_k_n_m: float,
    g_mps2: float,
) -> tuple[float, float, float, float, float]:
    m_b = _finite(bowl_mass_kg, "bowl_mass_kg", positive=True)
    m_r = _finite(rim_mass_kg, "rim_mass_kg", positive=True)
    r = _finite(radius_m, "radius_m", positive=True)
    k = _finite(spring_k_n_m, "spring_k_n_m", positive=True)
    g = _finite(g_mps2, "g_mps2", positive=True)
    return m_b, m_r, r, k, g


def kinetic_potential(
    x_m: float,
    phi_rad: float,
    xdot_mps: float,
    phidot_rad_s: float,
    *,
    bowl_mass_kg: float = 1.0,
    rim_mass_kg: float = 0.2,
    radius_m: float = 0.15,
    spring_k_n_m: float = 80.0,
    g_mps2: float = 9.8,
) -> dict[str, float]:
    """Return T, V, L, E for the spring-bowl + rim-mass model.

    Bowl translates vertically; rim mass rides at angle φ from the bottom:
    rim height = x − R cos φ (φ=0 at bottom). Horizontal rim speed R φ̇.
    """
    m_b, m_r, r, k, g = _params(
        bowl_mass_kg=bowl_mass_kg,
        rim_mass_kg=rim_mass_kg,
        radius_m=radius_m,
        spring_k_n_m=spring_k_n_m,
        g_mps2=g_mps2,
    )
    x = _finite(x_m, "x_m")
    phi = _finite(phi_rad, "phi_rad")
    xd = _finite(xdot_mps, "xdot_mps")
    pd = _finite(phidot_rad_s, "phidot_rad_s")
    # Rim vertical velocity: ẋ + R sinφ · φ̇
    v_rim_z = xd + r * math.sin(phi) * pd
    v_rim_x = r * math.cos(phi) * pd
    t_bowl = 0.5 * m_b * xd * xd
    t_rim = 0.5 * m_r * (v_rim_x * v_rim_x + v_rim_z * v_rim_z)
    kinetic = t_bowl + t_rim
    potential = 0.5 * k * x * x + m_b * g * x + m_r * g * (x - r * math.cos(phi))
    return {
        "kinetic_j": kinetic,
        "potential_j": potential,
        "lagrangian_j": kinetic - potential,
        "energy_j": kinetic + potential,
    }


def small_oscillation_freqs(
    *,
    bowl_mass_kg: float = 1.0,
    rim_mass_kg: float = 0.2,
    radius_m: float = 0.15,
    spring_k_n_m: float = 80.0,
    g_mps2: float = 9.8,
) -> dict[str, float]:
    """Return decoupled small-angle frequencies ω_x, ω_φ about equilibrium."""
    m_b, m_r, r, k, g = _params(
        bowl_mass_kg=bowl_mass_kg,
        rim_mass_kg=rim_mass_kg,
        radius_m=radius_m,
        spring_k_n_m=spring_k_n_m,
        g_mps2=g_mps2,
    )
    # Equilibrium: k x_eq + (m_b+m_r)g = 0 → x_eq = −(m_b+m_r)g/k
    x_eq = -(m_b + m_r) * g / k
    m_x = m_b + m_r
    omega_x = math.sqrt(k / m_x)
    # φ equation linearized: m_r R² φ̈ + m_r g R φ ≈ 0 → ω_φ = √(g/R)
    omega_phi = math.sqrt(g / r)
    return {
        "x_eq_m": x_eq,
        "omega_x_rad_s": omega_x,
        "omega_phi_rad_s": omega_phi,
        "period_x_s": 2.0 * math.pi / omega_x,
        "period_phi_s": 2.0 * math.pi / omega_phi,
    }


def manufactured_modal_state(
    t_s: float,
    *,
    amp_x_m: float = 0.01,
    amp_phi_rad: float = 0.05,
    bowl_mass_kg: float = 1.0,
    rim_mass_kg: float = 0.2,
    radius_m: float = 0.15,
    spring_k_n_m: float = 80.0,
    g_mps2: float = 9.8,
) -> dict[str, float]:
    """Evaluate a small-oscillation product solution (x about x_eq, φ about 0)."""
    t = _finite(t_s, "t_s", nonnegative=True)
    ax = _finite(amp_x_m, "amp_x_m", nonnegative=True)
    ap = _finite(amp_phi_rad, "amp_phi_rad", nonnegative=True)
    freqs = small_oscillation_freqs(
        bowl_mass_kg=bowl_mass_kg,
        rim_mass_kg=rim_mass_kg,
        radius_m=radius_m,
        spring_k_n_m=spring_k_n_m,
        g_mps2=g_mps2,
    )
    wx = freqs["omega_x_rad_s"]
    wp = freqs["omega_phi_rad_s"]
    x = freqs["x_eq_m"] + ax * math.cos(wx * t)
    xd = -ax * wx * math.sin(wx * t)
    xdd = -ax * wx * wx * math.cos(wx * t)
    phi = ap * math.cos(wp * t)
    pd = -ap * wp * math.sin(wp * t)
    pdd = -ap * wp * wp * math.cos(wp * t)
    energetics = kinetic_potential(
        x,
        phi,
        xd,
        pd,
        bowl_mass_kg=bowl_mass_kg,
        rim_mass_kg=rim_mass_kg,
        radius_m=radius_m,
        spring_k_n_m=spring_k_n_m,
        g_mps2=g_mps2,
    )
    # Linear EL residuals: M ẍ + k (x−x_eq) ≈ 0 and R φ̈ + g φ ≈ 0.
    m_b, m_r, r, k, g = _params(
        bowl_mass_kg=bowl_mass_kg,
        rim_mass_kg=rim_mass_kg,
        radius_m=radius_m,
        spring_k_n_m=spring_k_n_m,
        g_mps2=g_mps2,
    )
    # Linear EL about (x_eq, 0): M ẍ + k (x−x_eq) ≈ 0 and R φ̈ + g φ ≈ 0.
    el_x = (m_b + m_r) * xdd + k * (x - freqs["x_eq_m"])
    el_phi = r * pdd + g * phi
    return {
        "t_s": t,
        "x_m": x,
        "phi_rad": phi,
        "xdot_mps": xd,
        "phidot_rad_s": pd,
        "el_x_residual": el_x,
        "el_phi_residual": el_phi,
        "energy_j": energetics["energy_j"],
        **freqs,
    }
