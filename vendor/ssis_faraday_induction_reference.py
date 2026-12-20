"""Independent Faraday electromagnetic-induction closed-form reference (stdlib only).

SI units throughout: tesla (T), square metre (m²), metre (m), radian, weber (Wb),
volt (V), henry (H), ampere (A), second (s). Angle θ is the angle between the
uniform magnetic field **B** and the surface normal of a flat loop.

Sign conventions
----------------
- Flux Φ = B A cos θ (Wb). Positive flux follows the chosen surface-normal
  orientation.
- Faraday: ε = −N dΦ/dt (V). A still magnet (dΦ/dt = 0) induces ε = 0.
- Lenz: dΦ/dt > 0 ⇒ ε < 0; dΦ/dt < 0 ⇒ ε > 0; dΦ/dt = 0 ⇒ ε = 0.
- Motional emf: ε = B L v (V) with signed speed v (m/s).
- Inductor: ε = −L dI/dt (V).
- AC generator, cosine-flux / sine-emf: Φ(t) = B A cos(ω t),
  ε(t) = N B A ω sin(ω t) = −N dΦ/dt, so ε_max = N B A ω.

Video display values N = 8 turns, B = 0.5 T and L = 0.2 m are labels from the
source infographic, not a measured laboratory calibration.

This module does not run a field solver, circuit transient, or animation.
Vacuum permeability μ₀ is reused from ``maxwell_vacuum_reference.MU_0``.
"""

from __future__ import annotations

import math

from ssislib.maxwell_vacuum_reference import MU_0
from ssislib.vacuum_validation import _finite

# Infographic display values (not a measured lab calibration).
VIDEO_N_TURNS = 8
VIDEO_B_TESLA = 0.5
VIDEO_LENGTH_M = 0.2


def _finite_result(value: float, name: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{name} must be a finite number")
    return float(value)


def uniform_flux(b_tesla: float, area_m2: float, theta_rad: float) -> float:
    """Return uniform magnetic flux Φ = B A cos θ [Wb]."""
    b = _finite(b_tesla, "b_tesla")
    area = _finite(area_m2, "area_m2", positive=True)
    theta = _finite(theta_rad, "theta_rad")
    return _finite_result(b * area * math.cos(theta), "uniform_flux")


def faraday_emf(n_turns: float, dphi_dt: float) -> float:
    """Return Faraday emf ε = −N dΦ/dt [V]. A still magnet has dΦ/dt = 0 and ε = 0."""
    n = _finite(n_turns, "n_turns", positive=True)
    dphi = _finite(dphi_dt, "dphi_dt")
    return _finite_result(-n * dphi, "faraday_emf")


def lenz_emf_sign(dphi_dt: float) -> int:
    """Return the Lenz sign of ε = −dΦ/dt: −1, 0, or +1 from the sign of dΦ/dt."""
    dphi = _finite(dphi_dt, "dphi_dt")
    if dphi > 0.0:
        return -1
    if dphi < 0.0:
        return 1
    return 0


def motional_emf(b_tesla: float, length_m: float, velocity_m_s: float) -> float:
    """Return motional emf ε = B L v [V] with signed velocity v [m/s]."""
    b = _finite(b_tesla, "b_tesla")
    length = _finite(length_m, "length_m", positive=True)
    velocity = _finite(velocity_m_s, "velocity_m_s")
    return _finite_result(b * length * velocity, "motional_emf")


def solenoid_inductance(
    n_turns: float,
    area_m2: float,
    length_m: float,
    mu0: float = MU_0,
) -> float:
    """Return long-solenoid inductance L = μ₀ N² A / ℓ [H]."""
    n = _finite(n_turns, "n_turns", positive=True)
    area = _finite(area_m2, "area_m2", positive=True)
    length = _finite(length_m, "length_m", positive=True)
    mu = _finite(mu0, "mu0", positive=True)
    return _finite_result(mu * n * n * area / length, "solenoid_inductance")


def inductor_emf(inductance_h: float, di_dt: float) -> float:
    """Return self-induced emf ε = −L dI/dt [V]."""
    inductance = _finite(inductance_h, "inductance_h", positive=True)
    di = _finite(di_dt, "di_dt")
    return _finite_result(-inductance * di, "inductor_emf")


def generator_flux(
    b_tesla: float,
    area_m2: float,
    omega_rad_s: float,
    time_s: float,
) -> float:
    """Return generator loop flux Φ(t) = B A cos(ω t) [Wb]."""
    b = _finite(b_tesla, "b_tesla")
    area = _finite(area_m2, "area_m2", positive=True)
    omega = _finite(omega_rad_s, "omega_rad_s")
    time = _finite(time_s, "time_s")
    return _finite_result(b * area * math.cos(omega * time), "generator_flux")


def ac_generator_emf(
    n_turns: float,
    b_tesla: float,
    area_m2: float,
    omega_rad_s: float,
    time_s: float,
) -> float:
    """Return AC generator emf ε(t) = N B A ω sin(ω t) [V] from Φ = B A cos(ω t)."""
    n = _finite(n_turns, "n_turns", positive=True)
    b = _finite(b_tesla, "b_tesla")
    area = _finite(area_m2, "area_m2", positive=True)
    omega = _finite(omega_rad_s, "omega_rad_s")
    time = _finite(time_s, "time_s")
    return _finite_result(n * b * area * omega * math.sin(omega * time), "ac_generator_emf")
