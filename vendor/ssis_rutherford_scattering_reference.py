"""Independent Rutherford scattering closed-form reference (stdlib only).

Coulomb scattering of α on Au: tan(θ/2) = k qα qAu / (2 b KE) and
N(θ) ∝ 1/sin⁴(θ/2). Discrete trajectory histograms belong in FFSS;
trig identities belong in Aoi. Canonical owner: SciSeqInfSuites
``ssislib/rutherford_scattering_reference.py`` (vendored with local ``_finite``).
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


# Teaching defaults (SI-ish): 5 MeV α, Au Z=79, k·qα·qAu folded into kappa.
DEFAULT_KAPPA_J_M = 3.65e-26  # ≈ k |qα qAu| for Au α at lab scale
DEFAULT_KE_J = 8.01e-13  # 5 MeV


def scattering_angle_rad(
    impact_parameter_m: float,
    *,
    kappa_j_m: float = DEFAULT_KAPPA_J_M,
    kinetic_energy_j: float = DEFAULT_KE_J,
) -> dict[str, float]:
    """Return θ from tan(θ/2) = κ / (2 b KE)."""
    b = _finite(impact_parameter_m, "impact_parameter_m", positive=True)
    kappa = _finite(kappa_j_m, "kappa_j_m", positive=True)
    ke = _finite(kinetic_energy_j, "kinetic_energy_j", positive=True)
    half = math.atan(kappa / (2.0 * b * ke))
    theta = 2.0 * half
    return {
        "impact_parameter_m": b,
        "theta_rad": theta,
        "theta_deg": theta * 180.0 / math.pi,
        "half_angle_rad": half,
    }


def relative_yield(
    theta_rad: float,
    *,
    floor: float = 1e-12,
) -> dict[str, float]:
    """Return N ∝ 1/sin⁴(θ/2) (relative; no absolute cross-section)."""
    theta = _finite(theta_rad, "theta_rad")
    if not 0.0 < theta < math.pi:
        raise ValueError("theta_rad must be in (0, π)")
    s = math.sin(0.5 * theta)
    if abs(s) < floor:
        raise ValueError("theta_rad too close to 0 for sin⁴ law")
    n = 1.0 / (s ** 4)
    return {"theta_rad": theta, "relative_n": n, "sin_half": s}


def forward_dominance(
    *,
    theta_small_rad: float = math.radians(10.0),
    theta_large_rad: float = math.radians(90.0),
) -> dict[str, float]:
    """Accept N(small) ≫ N(large) for Rutherford 1/sin⁴(θ/2)."""
    small = relative_yield(theta_small_rad)
    large = relative_yield(theta_large_rad)
    ratio = small["relative_n"] / large["relative_n"]
    return {
        "theta_small_rad": small["theta_rad"],
        "theta_large_rad": large["theta_rad"],
        "n_small": small["relative_n"],
        "n_large": large["relative_n"],
        "forward_ratio": ratio,
        "forward_dominant": ratio > 1.0,
    }
