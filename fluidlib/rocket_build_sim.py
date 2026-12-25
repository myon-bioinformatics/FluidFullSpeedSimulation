"""Discrete walk of the rocket-building short.

The walk takes one declared successor per step. The short prints no
construction timeline, so the axis is the step count and progress is
``step / last step``. No hop has a printed duration, so ``1/t`` stays
unset.

Printed labels are exhaust at 10000 km/h, orbital flight at 28000 km/h,
propellant share 0.9, two stages, and liquid oxygen at -183 °C. The short
prints neither an orbit radius nor an Earth mass. Model Earth mass and
radius are reproduction values, not measurements. Circular speed and the
existing rocket-ascent burnout stay in the vendored closed forms. The
vertical ascent experiment ``rocket_ascent_sim`` is a different walk.
This is a still walk, not an animation.
"""

from __future__ import annotations

from typing import Any

from .ssis_fresnel_afir_bind import load_ssis_reference

BUILD_ORDER = (
    "wrapped_match",
    "heated_flight",
    "packed_tube",
    "two_tanks",
    "nozzle",
    "building_height",
    "gimbal",
    "propellant_mass",
    "staging",
    "orbit",
)
PROPELLANT_SHARE = 0.9
STAGES = 2


def _reference():
    return load_ssis_reference("rocket_build")


def _advance(state: str, proposed: str) -> str:
    index = BUILD_ORDER.index(state)
    if index + 1 >= len(BUILD_ORDER) or BUILD_ORDER[index + 1] != proposed:
        raise ValueError(f"{proposed} is not the successor of {state}")
    return proposed


def simulate_rocket_build() -> dict[str, Any]:
    """Walk the declared assembly. The horizontal axis is the step count."""
    reference = _reference()
    state = BUILD_ORDER[0]
    last = len(BUILD_ORDER) - 1
    frames = [{
        "step": 0,
        "progress": 0.0,
        "state": state,
        "rate": None,
    }]
    for step, nxt in enumerate(BUILD_ORDER[1:], start=1):
        state = _advance(state, nxt)
        frames.append({
            "step": step,
            "progress": step / last,
            "state": state,
            "rate": None,
        })
    steps = [frame["step"] for frame in frames]
    if steps != list(range(len(BUILD_ORDER))):
        raise ValueError("walk stopped before the last declared step")
    facts = reference.rocket_build_display_facts()
    printed_exhaust = reference.printed_exhaust_mps()
    printed_orbit = reference.printed_orbit_mps()
    model_circular = reference.model_circular_orbit_mps()
    return {
        "states": [frame["state"] for frame in frames],
        "frames": frames,
        "axis": "step",
        "timeline_printed": False,
        "final_progress": frames[-1]["progress"],
        "propellant_share": PROPELLANT_SHARE,
        "remaining_share": 1.0 - PROPELLANT_SHARE,
        "printed_exhaust_mps": printed_exhaust,
        "printed_orbit_mps": printed_orbit,
        "printed_orbit_exceeds_exhaust": printed_orbit > printed_exhaust,
        "printed_oxygen_c": facts["printed_oxygen_c"],
        "stages": STAGES,
        "stages_after_separation": STAGES - 1,
        "model_circular_orbit_mps": model_circular,
        "model_escape_mps": reference.model_escape_mps(),
        "printed_orbit_equals_model_circular": printed_orbit == model_circular,
        "burnout": reference.model_burnout(),
        "video_prints_orbit_radius": facts["video_prints_orbit_radius"],
        "video_prints_earth_mass": facts["video_prints_earth_mass"],
        "animation_played": False,
        "last_state": frames[-1]["state"],
    }
