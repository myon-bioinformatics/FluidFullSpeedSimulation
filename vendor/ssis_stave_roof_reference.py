"""Snow on a pitched roof, from Coulomb friction (stdlib only).

A mass ``m`` on a roof of pitch ``θ`` from the horizontal has

    ``N = m g cos θ``,
    ``F_down = m g sin θ``.

Static friction holds while ``F_down ≤ μ_s N``. For ``0 ≤ θ < π/2`` this
is the same test as ``tan θ ≤ μ_s``. The snow slides when the inequality
is strict the other way.

The short says a shallow roof is crushed by snow and a steep roof lets
the snow slide. It prints neither the pitch nor the friction coefficient.
The model pair ``μ_s = 0.5``, shallow ``20°``, steep ``60°`` is a labeled
reproduction value, not a measurement from the video.

This module does not integrate a slide, estimate a snow load, or claim a
measured roof angle. Friction magnitudes stay in ``friction_reference``.
"""

from __future__ import annotations

import math

from ssislib.exam_science_common import STANDARD_GRAVITY_MPS2
from ssislib.friction_reference import static_friction_limit
from ssislib.vacuum_validation import _finite

MODEL_MU_S = 0.5
MODEL_SHALLOW_PITCH_DEG = 20.0
MODEL_STEEP_PITCH_DEG = 60.0
MODEL_MASS_KG = 1.0
SOURCE_LINE = "https://youtube.com/shorts/cZUy0j0VU38"


def _pitch(pitch_rad: float) -> float:
    pitch = _finite(pitch_rad, "pitch_rad", nonnegative=True)
    if pitch >= math.pi / 2.0:
        raise ValueError("pitch_rad must be in [0, π/2)")
    return pitch


def roof_normal_n(mass_kg: float, pitch_rad: float, *, g_mps2: float = STANDARD_GRAVITY_MPS2) -> float:
    """Return ``N = m g cos θ`` [N]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    pitch = _pitch(pitch_rad)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    return mass * gravity * math.cos(pitch)


def roof_downslope_n(mass_kg: float, pitch_rad: float, *, g_mps2: float = STANDARD_GRAVITY_MPS2) -> float:
    """Return the downslope weight component ``m g sin θ`` [N]."""
    mass = _finite(mass_kg, "mass_kg", positive=True)
    pitch = _pitch(pitch_rad)
    gravity = _finite(g_mps2, "g_mps2", positive=True)
    return mass * gravity * math.sin(pitch)


def snow_slides(pitch_rad: float, mu_s: float, *, mass_kg: float = MODEL_MASS_KG, g_mps2: float = STANDARD_GRAVITY_MPS2) -> bool:
    """True when the downslope component exceeds the static friction limit."""
    pitch = _pitch(pitch_rad)
    coefficient = _finite(mu_s, "mu_s", nonnegative=True)
    normal = roof_normal_n(mass_kg, pitch, g_mps2=g_mps2)
    downslope = roof_downslope_n(mass_kg, pitch, g_mps2=g_mps2)
    held = downslope <= static_friction_limit(coefficient, normal)
    tangent = math.tan(pitch) > coefficient
    if held == tangent:
        raise ValueError("friction hold and tan comparison disagree")
    return not held


def model_snow_holds() -> bool:
    """Shallow model roof holds the snow. Not a measured pitch."""
    return not snow_slides(math.radians(MODEL_SHALLOW_PITCH_DEG), MODEL_MU_S)


def model_snow_slides() -> bool:
    """Steep model roof lets the snow slide. Not a measured pitch."""
    return snow_slides(math.radians(MODEL_STEEP_PITCH_DEG), MODEL_MU_S)


def stave_roof_display_facts() -> dict[str, object]:
    return {
        "video_prints_pitch": False,
        "video_prints_friction": False,
        "model_mu_s": MODEL_MU_S,
        "model_shallow_pitch_deg": MODEL_SHALLOW_PITCH_DEG,
        "model_steep_pitch_deg": MODEL_STEEP_PITCH_DEG,
        "source": SOURCE_LINE,
    }
