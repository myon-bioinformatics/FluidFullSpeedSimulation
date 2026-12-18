"""Independent Klein-Gordon dispersion closed-form reference (stdlib only).

Closed-form identities for the relativistic free-field dispersion
ω² = c² k² + (m c² / ℏ)², phase/group velocities with v_p · v_g = c², and the
energy-momentum relation E² = p² c² + m² c⁴ (via E = ℏ ω, p = ℏ k).

This module does not run a field solver or wave-packet simulation. Discrete
packet stills and numerical acceptance belong in FluidFullSpeedSimulation;
pure math proposition checks belong in Aoi.
"""

from __future__ import annotations

import math

# CODATA-consistent SI defaults (same spirit as einstein_gr_reference / Maxwell).
C_MPS = 299792458.0
HBAR_J_S = 1.054571817e-34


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


def _kg_params(k, *, mass, c, hbar):
    """Validate shared Klein-Gordon parameters; return (k, mass, c, hbar)."""
    k_val = _finite(k, "k")
    m_val = _finite(mass, "mass", nonnegative=True)
    c_val = _finite(c, "c", positive=True)
    hbar_val = _finite(hbar, "hbar", positive=True)
    return k_val, m_val, c_val, hbar_val


def compton_wavenumber(
    mass: float,
    *,
    c: float = 1.0,
    hbar: float = 1.0,
) -> float:
    """Return the Compton wave number μ = m c / ℏ [1/length]."""
    m_val = _finite(mass, "mass", nonnegative=True)
    c_val = _finite(c, "c", positive=True)
    hbar_val = _finite(hbar, "hbar", positive=True)
    return m_val * c_val / hbar_val


def dispersion_omega(
    k: float,
    *,
    mass: float = 0.0,
    c: float = 1.0,
    hbar: float = 1.0,
) -> float:
    """Return ω(k) = √(c² k² + (m c² / ℏ)²) ≥ 0."""
    k_val, m_val, c_val, hbar_val = _kg_params(k, mass=mass, c=c, hbar=hbar)
    rest = (m_val * c_val * c_val) / hbar_val
    return math.sqrt((c_val * k_val) ** 2 + rest * rest)


def phase_velocity(
    k: float,
    *,
    mass: float = 0.0,
    c: float = 1.0,
    hbar: float = 1.0,
) -> float:
    """Return phase velocity v_p = ω / k (requires k ≠ 0)."""
    k_val, m_val, c_val, hbar_val = _kg_params(k, mass=mass, c=c, hbar=hbar)
    if k_val == 0.0:
        raise ValueError("k must be nonzero for phase_velocity")
    omega = dispersion_omega(k_val, mass=m_val, c=c_val, hbar=hbar_val)
    return omega / k_val


def group_velocity(
    k: float,
    *,
    mass: float = 0.0,
    c: float = 1.0,
    hbar: float = 1.0,
) -> float:
    """Return group velocity v_g = dω/dk = c² k / ω.

    Requires ω ≠ 0 (rejected when mass = 0 and k = 0).
    """
    k_val, m_val, c_val, hbar_val = _kg_params(k, mass=mass, c=c, hbar=hbar)
    omega = dispersion_omega(k_val, mass=m_val, c=c_val, hbar=hbar_val)
    if omega == 0.0:
        raise ValueError("omega must be nonzero for group_velocity")
    return (c_val * c_val * k_val) / omega


def phase_group_product(
    k: float,
    *,
    mass: float = 0.0,
    c: float = 1.0,
    hbar: float = 1.0,
) -> float:
    """Return v_p · v_g, which equals c² for every allowed (k, m, c, ℏ)."""
    return phase_velocity(k, mass=mass, c=c, hbar=hbar) * group_velocity(
        k, mass=mass, c=c, hbar=hbar
    )


def energy_momentum_residual(
    energy: float,
    momentum: float,
    *,
    mass: float = 0.0,
    c: float = 1.0,
) -> float:
    """Return E² − p² c² − m² c⁴ (zero on the mass shell)."""
    e_val = _finite(energy, "energy")
    p_val = _finite(momentum, "momentum")
    m_val = _finite(mass, "mass", nonnegative=True)
    c_val = _finite(c, "c", positive=True)
    return e_val * e_val - (p_val * c_val) ** 2 - (m_val * c_val * c_val) ** 2


def tweet_example_velocities(
    *,
    mass: float = 1.0,
    c: float = 1.0,
    hbar: float = 1.0,
) -> dict[str, float]:
    """Return the @matheorems Klein-Gordon display example velocities.

    Choosing |k| = μ = m c / ℏ yields the nondimensional pair
    v_g / c = 1/√2 ≈ 0.707 and v_p / c = √2 ≈ 1.414 (tweet: ~0.71c / ~1.41c),
    with v_p · v_g = c² exactly in exact arithmetic.
    """
    m_val = _finite(mass, "mass", positive=True)
    c_val = _finite(c, "c", positive=True)
    hbar_val = _finite(hbar, "hbar", positive=True)
    k = compton_wavenumber(m_val, c=c_val, hbar=hbar_val)
    omega = dispersion_omega(k, mass=m_val, c=c_val, hbar=hbar_val)
    vp = phase_velocity(k, mass=m_val, c=c_val, hbar=hbar_val)
    vg = group_velocity(k, mass=m_val, c=c_val, hbar=hbar_val)
    return {
        "k": k,
        "mu": k,
        "omega": omega,
        "phase_velocity": vp,
        "group_velocity": vg,
        "phase_over_c": vp / c_val,
        "group_over_c": vg / c_val,
        "phase_group_product": vp * vg,
        "c_squared": c_val * c_val,
    }
