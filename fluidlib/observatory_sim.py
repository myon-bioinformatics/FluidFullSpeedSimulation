"""Discrete walk of the secret-observatory short.

The walk takes one declared successor per step. The short prints no
construction timeline, so the axis is the step count and progress is
``step / last step``. No hop has a printed duration, so ``1/t`` stays
unset.

Printed heights and the landing spacing are labels from the short. The
chute comparison and the copper path use the vendored closed forms. The
short prints neither pitch, friction, resistivity, length, nor section.
Model bolt length, loose-layer thickness, span, and the chute pair are
reproduction values, not measurements. This is a still walk, not an
animation.
"""

from __future__ import annotations

from typing import Any

from .ssis_fresnel_afir_bind import load_ssis_reference

BUILD_ORDER = (
    "shovel",
    "rock_at_1m",
    "adit",
    "vertical_debris",
    "inclined_shaft",
    "stairs_buried_at_3m",
    "chute",
    "straight_slip",
    "landings",
    "dark_at_8m",
    "light_window",
    "water_at_12m",
    "side_ditch",
    "loose_roof_at_16m",
    "rock_bolts",
    "summit_at_20m",
    "lightning_rod",
    "pillar",
    "observatory",
)
PRINTED_HEIGHTS_M = (1, 3, 8, 12, 16, 20)
LANDING_SPACING_M = 4
SUMMIT_M = 20
MODEL_LOOSE_LAYER_M = 1.2
MODEL_BOLT_M = 2.0
MODEL_SHORT_BOLT_M = 0.8
MODEL_SPAN_M = 6.0


def _reference():
    return load_ssis_reference("observatory")


def _advance(state: str, proposed: str) -> str:
    index = BUILD_ORDER.index(state)
    if index + 1 >= len(BUILD_ORDER) or BUILD_ORDER[index + 1] != proposed:
        raise ValueError(f"{proposed} is not the successor of {state}")
    return proposed


def simulate_observatory() -> dict[str, Any]:
    """Walk the declared excavation. The horizontal axis is the step count."""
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
    facts = reference.observatory_display_facts()
    landings = tuple(range(LANDING_SPACING_M, SUMMIT_M + 1, LANDING_SPACING_M))
    return {
        "states": [frame["state"] for frame in frames],
        "frames": frames,
        "axis": "step",
        "timeline_printed": False,
        "final_progress": frames[-1]["progress"],
        "printed_heights_m": PRINTED_HEIGHTS_M,
        "heights_increase": all(
            left < right for left, right in zip(PRINTED_HEIGHTS_M, PRINTED_HEIGHTS_M[1:])
        ),
        "landing_heights_m": landings,
        "landing_count": SUMMIT_M // LANDING_SPACING_M,
        "model_bolt_reaches": MODEL_BOLT_M > MODEL_LOOSE_LAYER_M,
        "model_short_bolt_reaches": MODEL_SHORT_BOLT_M > MODEL_LOOSE_LAYER_M,
        "pillar_half_span_m": MODEL_SPAN_M / 2.0,
        "shallow_chute_holds": reference.model_chute_holds(),
        "steep_chute_slides": reference.model_chute_slides(),
        "conductor_resistance_ohm": reference.conductor_resistance_ohm(),
        "model_conductor_current_a": reference.model_conductor_current_a(),
        "video_prints_pitch": facts["video_prints_pitch"],
        "video_prints_friction": facts["video_prints_friction"],
        "animation_played": False,
        "last_state": frames[-1]["state"],
    }
