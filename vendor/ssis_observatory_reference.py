"""Closed forms named by the secret-observatory short (stdlib only).

The short digs an inclined shaft, slides debris down a timber chute, and
takes lightning from a summit rod through copper to a buried plate. It
prints none of the pitch, friction, resistivity, length, or section.

Chute debris uses the same Coulomb comparison as a pitched roof:
it slides when ``tan θ > μ_s``. The conductor uses ``R = ρ L / A`` and
Ohm's law. Model numbers below are labeled reproduction values, not
measurements from the video.

This module does not integrate a slide, size a rock bolt, or claim a
measured lightning current. Friction stays in ``friction_reference``,
resistivity in ``resistivity_reference``, and Ohm's law in
``circuit_law_reference``.
"""

from __future__ import annotations

import math

from ssislib.circuit_law_reference import ohm_current
from ssislib.friction_reference import static_friction_limit
from ssislib.resistivity_reference import resistance_from_resistivity
from ssislib.vacuum_validation import _finite

MODEL_MU_S = 0.5
MODEL_SHALLOW_PITCH_DEG = 15.0
MODEL_STEEP_PITCH_DEG = 40.0
MODEL_MASS_KG = 1.0
MODEL_G_MPS2 = 9.80665
MODEL_COPPER_RESISTIVITY_OHM_M = 1.724e-8
MODEL_CONDUCTOR_LENGTH_M = 20.0
MODEL_CONDUCTOR_AREA_M2 = 1.0e-5
MODEL_LIGHTNING_VOLTAGE_V = 1.0
SOURCE_LINE = "https://youtube.com/shorts/yBizPqCA41w"


def _pitch(pitch_rad: float) -> float:
    pitch = _finite(pitch_rad, "pitch_rad", nonnegative=True)
    if pitch >= math.pi / 2.0:
        raise ValueError("pitch_rad must be in [0, π/2)")
    return pitch


def chute_normal_n(mass_kg: float, pitch_rad: float, *, g_mps2: float = MODEL_G_MPS2) -> float:
    """Return ``N = m g cos θ`` [N] on the chute."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    pitch = _pitch(pitch_rad)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    return mass * gravity * math.cos(pitch)


def chute_downslope_n(mass_kg: float, pitch_rad: float, *, g_mps2: float = MODEL_G_MPS2) -> float:
    """Return the downslope weight ``m g sin θ`` [N] on the chute."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    pitch = _pitch(pitch_rad)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    return mass * gravity * math.sin(pitch)


def chute_slides(pitch_rad: float, mu_s: float, *, mass_kg: float = MODEL_MASS_KG, g_mps2: float = MODEL_G_MPS2) -> bool:
    """True when the downslope component exceeds the static friction limit."""
    pitch = _pitch(pitch_rad)
    mu = _finite(mu_s, "mu_s", nonnegative=True)
    downslope = chute_downslope_n(mass_kg, pitch, g_mps2=g_mps2)
    limit = static_friction_limit(mu, chute_normal_n(mass_kg, pitch, g_mps2=g_mps2))
    return downslope > limit


def model_chute_holds() -> bool:
    """Shallow model chute holds the debris. Not a measured pitch."""
    return not chute_slides(math.radians(MODEL_SHALLOW_PITCH_DEG), MODEL_MU_S)


def model_chute_slides() -> bool:
    """Steep model chute lets the debris slide. Not a measured pitch."""
    return chute_slides(math.radians(MODEL_STEEP_PITCH_DEG), MODEL_MU_S)


def conductor_resistance_ohm(
    resistivity_ohm_m: float = MODEL_COPPER_RESISTIVITY_OHM_M,
    length_m: float = MODEL_CONDUCTOR_LENGTH_M,
    area_m2: float = MODEL_CONDUCTOR_AREA_M2,
) -> float:
    """Return ``R = ρ L / A`` [Ω] for the copper path."""
    return resistance_from_resistivity(resistivity_ohm_m, length_m, area_m2)


def model_conductor_current_a(voltage_v: float = MODEL_LIGHTNING_VOLTAGE_V) -> float:
    """Return the model current ``I = V / R`` [A]. Not a measured strike."""
    return ohm_current(voltage_v, conductor_resistance_ohm())


def observatory_display_facts() -> dict[str, object]:
    return {
        "video_prints_pitch": False,
        "video_prints_friction": False,
        "video_prints_resistivity": False,
        "video_prints_conductor_length": False,
        "video_prints_conductor_area": False,
        "model_mu_s": MODEL_MU_S,
        "model_shallow_pitch_deg": MODEL_SHALLOW_PITCH_DEG,
        "model_steep_pitch_deg": MODEL_STEEP_PITCH_DEG,
        "model_copper_resistivity_ohm_m": MODEL_COPPER_RESISTIVITY_OHM_M,
        "model_conductor_length_m": MODEL_CONDUCTOR_LENGTH_M,
        "model_conductor_area_m2": MODEL_CONDUCTOR_AREA_M2,
        "source": SOURCE_LINE,
    }
