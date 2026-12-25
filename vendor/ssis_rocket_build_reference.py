"""Closed forms named by the rocket-building short (stdlib only).

The short prints exhaust at 10000 km/h, orbital flight at 28000 km/h, and
liquid oxygen at -183 °C. It prints neither an orbit radius nor a
gravitational parameter.

Circular speed stays ``sqrt(G M / r)`` in ``orbital_speed_reference``.
The vertical rocket equation stays in ``rocket_ascent_reference``. This
module converts the printed km/h labels and records that the video does
not print the radius. Model Earth mass and radius are labeled
reproduction values, not measurements from the video.
"""

from __future__ import annotations

from ssislib.orbital_speed_reference import circular_orbit_speed, escape_speed
from ssislib.rocket_ascent_reference import rocket_tsiolkovsky_burnout
from ssislib.vacuum_validation import _finite

PRINTED_EXHAUST_KMH = 10000.0
PRINTED_ORBIT_KMH = 28000.0
PRINTED_OXYGEN_C = -183.0
MODEL_EARTH_MASS_KG = 5.972e24
MODEL_EARTH_RADIUS_M = 6.371e6
SOURCE_LINE = "https://youtube.com/shorts/YCPWPdO_HzM"


def kmh_to_mps(speed_kmh: float) -> float:
    """Return ``km/h`` as ``m/s``."""
    speed = _finite(speed_kmh, "speed_kmh")
    return _finite(speed / 3.6, "kmh_to_mps")


def printed_exhaust_mps() -> float:
    return kmh_to_mps(PRINTED_EXHAUST_KMH)


def printed_orbit_mps() -> float:
    return kmh_to_mps(PRINTED_ORBIT_KMH)


def model_circular_orbit_mps() -> float:
    """Circular speed at the model Earth radius. Not a measured orbit."""
    return circular_orbit_speed(MODEL_EARTH_MASS_KG, MODEL_EARTH_RADIUS_M)


def model_escape_mps() -> float:
    """Escape speed at the model Earth radius. Not printed by the short."""
    return escape_speed(MODEL_EARTH_MASS_KG, MODEL_EARTH_RADIUS_M)


def model_burnout() -> dict[str, float]:
    """Tsiolkovsky burnout for the existing rocket-ascent defaults."""
    return rocket_tsiolkovsky_burnout()


def rocket_build_display_facts() -> dict[str, object]:
    return {
        "video_prints_orbit_radius": False,
        "video_prints_earth_mass": False,
        "printed_exhaust_kmh": PRINTED_EXHAUST_KMH,
        "printed_orbit_kmh": PRINTED_ORBIT_KMH,
        "printed_oxygen_c": PRINTED_OXYGEN_C,
        "model_earth_mass_kg": MODEL_EARTH_MASS_KG,
        "model_earth_radius_m": MODEL_EARTH_RADIUS_M,
        "source": SOURCE_LINE,
    }
