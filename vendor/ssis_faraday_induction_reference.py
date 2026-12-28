"""Independent Faraday electromagnetic-induction closed-form reference (stdlib only).

SI units throughout: tesla (T), square metre (m²), metre (m), radian, weber (Wb),
volt (V), henry (H), ampere (A), second (s), joule (J). Angle θ is the angle between the
uniform magnetic field **B** and the surface normal of a flat loop.

Sign conventions
----------------
- Flux Φ = B A cos θ (Wb). Positive flux follows the chosen surface-normal
  orientation.
- Faraday: ε = −N dΦ/dt (V). A still magnet (dΦ/dt = 0) induces ε = 0.
- Lenz: dΦ/dt > 0 ⇒ ε < 0; dΦ/dt < 0 ⇒ ε > 0; dΦ/dt = 0 ⇒ ε = 0.
- Motional emf: ε = B L v (V) with signed speed v (m/s).
- Inductor: ε = −L dI/dt (V).
- Inductor energy ``U = (1/2) L I²`` [J] is nonnegative.
- Coupled-inductor energy ``U = (1/2) L1 I1² + (1/2) L2 I2² + M I1 I2`` [J].
  Passive coupling requires ``|M| ≤ sqrt(L1 L2)``.
- AC generator, cosine-flux / sine-emf: Φ(t) = B A cos(ω t),
  ε(t) = N B A ω sin(ω t) = −N dΦ/dt, so ε_max = N B A ω.
- Rotating rod: ε = (1/2) B ω ℓ² (V), the integral of B (ω r) dr from the
  pivot to the tip. Signed ω follows the signed-speed convention of the
  motional emf.
- Mutual induction: ε₂ = −M dI₁/dt (V). Signed M follows the winding sense.
- Induced current: I = ε / R (A), delegated to ``circuit_law_reference.ohm_current``.
- Eddy current: circulating induced current I = B w v / R (A) of a loop
  crossing a field edge, from the motional emf and Ohm's law.
- Eddy-current drag on a loop of leading-edge width w moving at speed v into
  or out of a field region: F = −(B² w² / R) v (N), opposite to v (Lenz).
- Inductive reactance: X_L = 2 π f L = ω L (Ω).
- Ideal transformer ratio V_s / V_p = N_s / N_p stays in
  ``ac_transmission_reference.ideal_transformer``.

``INDUCTION_RELATIONS`` lists the fifteen electromagnetic-induction
relationships with the module and function that owns each closed form.

Video display values N = 8 turns, B = 0.5 T and L = 0.2 m are labels from the
source infographic, not a measured laboratory calibration.

This module does not run a field solver, circuit transient, or animation.
Vacuum permeability μ₀ is reused from ``maxwell_vacuum_reference.MU_0``.
"""

from __future__ import annotations

import importlib
import math

from ssislib.circuit_law_reference import ohm_current
from ssislib.maxwell_vacuum_reference import MU_0
from ssislib.vacuum_validation import _finite

# Infographic display values (not a measured lab calibration).
VIDEO_N_TURNS = 8
VIDEO_B_TESLA = 0.5
VIDEO_LENGTH_M = 0.2


def uniform_flux(b_tesla: float, area_m2: float, theta_rad: float) -> float:
    """Return uniform magnetic flux Φ = B A cos θ [Wb]."""
    b = _finite(b_tesla, "b_tesla")
    area = _finite(area_m2, "area_m2", positive=True)
    theta = _finite(theta_rad, "theta_rad")
    return _finite(b * area * math.cos(theta), "uniform_flux")


def faraday_emf(n_turns: float, dphi_dt: float) -> float:
    """Return Faraday emf ε = −N dΦ/dt [V]. A still magnet has dΦ/dt = 0 and ε = 0."""
    n = _finite(n_turns, "n_turns", positive=True)
    dphi = _finite(dphi_dt, "dphi_dt")
    return _finite(-n * dphi, "faraday_emf")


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
    return _finite(b * length * velocity, "motional_emf")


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
    return _finite(mu * n * n * area / length, "solenoid_inductance")


def inductor_emf(inductance_h: float, di_dt: float) -> float:
    """Return self-induced emf ε = −L dI/dt [V]."""
    inductance = _finite(inductance_h, "inductance_h", positive=True)
    di = _finite(di_dt, "di_dt")
    return _finite(-inductance * di, "inductor_emf")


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
    return _finite(b * area * math.cos(omega * time), "generator_flux")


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
    return _finite(n * b * area * omega * math.sin(omega * time), "ac_generator_emf")


def inductor_stored_energy(inductance_h: float, current_a: float) -> float:
    """Return inductor energy ``U = (1/2) L I²`` [J]."""
    inductance = _finite(inductance_h, "inductance_h", positive=True)
    current = _finite(current_a, "current_a")
    energy = 0.5 * inductance * current * current
    return _finite(energy, "inductor_stored_energy")


def mutual_inductor_energy(
    inductance1_h: float,
    inductance2_h: float,
    mutual_h: float,
    current1_a: float,
    current2_a: float,
) -> float:
    """Return coupled-inductor energy ``(1/2) L1 I1² + (1/2) L2 I2² + M I1 I2`` [J]."""
    inductance1 = _finite(inductance1_h, "inductance1_h", positive=True)
    inductance2 = _finite(inductance2_h, "inductance2_h", positive=True)
    mutual = _finite(mutual_h, "mutual_h")
    current1 = _finite(current1_a, "current1_a")
    current2 = _finite(current2_a, "current2_a")
    if abs(mutual) > math.sqrt(inductance1 * inductance2):
        raise ValueError("mutual_h magnitude must be <= sqrt(inductance1_h * inductance2_h)")
    energy = (
        inductor_stored_energy(inductance1, current1)
        + inductor_stored_energy(inductance2, current2)
        + mutual * current1 * current2
    )
    return _finite(energy, "mutual_inductor_energy")


def rotating_rod_emf(
    b_tesla: float,
    length_m: float,
    omega_rad_s: float,
) -> float:
    """Return rotating-rod emf ε = (1/2) B ω ℓ² [V] between pivot and tip, signed ω."""
    b = _finite(b_tesla, "b_tesla")
    length = _finite(length_m, "length_m", positive=True)
    omega = _finite(omega_rad_s, "omega_rad_s")
    return _finite(0.5 * b * omega * length * length, "rotating_rod_emf")


def mutual_induction_emf(mutual_h: float, di1_dt: float) -> float:
    """Return mutually induced emf ε₂ = −M dI₁/dt [V] with signed mutual inductance M."""
    mutual = _finite(mutual_h, "mutual_h")
    di = _finite(di1_dt, "di1_dt")
    return _finite(-mutual * di, "mutual_induction_emf")


def induced_current(emf_v: float, resistance_ohm: float) -> float:
    """Return induced current ``I = ε / R`` [A] through ``circuit_law_reference.ohm_current``."""
    emf = _finite(emf_v, "emf_v")
    return ohm_current(emf, resistance_ohm)


def eddy_circulating_current(
    b_tesla: float,
    width_m: float,
    velocity_m_s: float,
    resistance_ohm: float,
) -> float:
    """Return the circulating eddy current ``I = B w v / R`` [A] of a loop crossing a field edge."""
    emf = motional_emf(b_tesla, width_m, velocity_m_s)
    return induced_current(emf, resistance_ohm)


def eddy_current_drag_force(
    b_tesla: float,
    width_m: float,
    velocity_m_s: float,
    resistance_ohm: float,
) -> float:
    """Return eddy-current drag ``F = −(B² w² / R) v`` [N], opposite to the signed speed v."""
    b = _finite(b_tesla, "b_tesla")
    width = _finite(width_m, "width_m", positive=True)
    velocity = _finite(velocity_m_s, "velocity_m_s")
    resistance = _finite(resistance_ohm, "resistance_ohm", positive=True)
    return _finite(-(b * b * width * width / resistance) * velocity, "eddy_current_drag_force")


def inductive_reactance(frequency_hz: float, inductance_h: float) -> float:
    """Return inductive reactance ``X_L = 2 π f L`` [Ω] for nonnegative frequency f."""
    frequency = _finite(frequency_hz, "frequency_hz", nonnegative=True)
    inductance = _finite(inductance_h, "inductance_h", positive=True)
    return _finite(2.0 * math.pi * frequency * inductance, "inductive_reactance")


# Fifteen electromagnetic-induction relationships: (number, name, closed form,
# owning module, owning function). Existing owners are reused, not copied.
INDUCTION_RELATIONS = (
    (1, "magnetic_flux", "Φ = B A cos θ", "faraday_induction_reference", "uniform_flux"),
    (2, "faraday_law", "ε = −N dΦ/dt", "faraday_induction_reference", "faraday_emf"),
    (3, "lenz_law", "sign ε = −sign dΦ/dt", "faraday_induction_reference", "lenz_emf_sign"),
    (4, "motional_emf", "ε = B ℓ v", "faraday_induction_reference", "motional_emf"),
    (5, "rotating_rod", "ε = (1/2) B ω ℓ²", "faraday_induction_reference", "rotating_rod_emf"),
    (6, "rotating_coil_flux", "Φ = B A cos(ω t)", "faraday_induction_reference", "generator_flux"),
    (7, "ac_generator", "ε = N B A ω sin(ω t)", "faraday_induction_reference", "ac_generator_emf"),
    (8, "induced_current", "I = ε / R", "faraday_induction_reference", "induced_current"),
    (9, "self_induction", "ε = −L dI/dt", "faraday_induction_reference", "inductor_emf"),
    (10, "mutual_induction", "ε₂ = −M dI₁/dt", "faraday_induction_reference", "mutual_induction_emf"),
    (11, "solenoid_inductance", "L = μ N² A / ℓ", "faraday_induction_reference", "solenoid_inductance"),
    (12, "magnetic_energy", "U = (1/2) L I²", "faraday_induction_reference", "inductor_stored_energy"),
    (13, "ideal_transformer", "V_s / V_p = N_s / N_p", "ac_transmission_reference", "ideal_transformer"),
    (14, "eddy_currents", "I = B w v / R", "faraday_induction_reference", "eddy_circulating_current"),
    (15, "inductive_reactance", "X_L = 2 π f L", "faraday_induction_reference", "inductive_reactance"),
)


def induction_relation_function(number: int):
    """Return the callable that owns relationship ``number`` (1..15) in ``INDUCTION_RELATIONS``."""
    if type(number) is not int or not 1 <= number <= len(INDUCTION_RELATIONS):
        raise ValueError("number must be an integer from 1 to 15")
    _, _, _, module, function = INDUCTION_RELATIONS[number - 1]
    return getattr(importlib.import_module("ssislib." + module), function)
