"""Discrete assembly of the stave church from the published short.

The walk takes one declared successor per step. The short prints no
construction timeline, so the axis is the step count and progress is
``step / last step``. No hop has a printed duration, so ``1/t`` stays
unset.

Snow on the roof uses the vendored closed form: it holds while
``tan θ ≤ μ_s`` and slides when the pitch is steeper. The short prints
neither pitch nor friction. The model pair is a reproduction value, not
a measurement. This is a still walk, not an animation.
"""

from __future__ import annotations

import math
from typing import Any

from .ssis_fresnel_afir_bind import load_ssis_reference

BUILD_ORDER = (
    "soil_post",
    "stone_base",
    "four_beams",
    "mast_posts",
    "corner_posts",
    "wind_braces",
    "wall_boards",
    "wedge",
    "steep_roofs",
    "wooden_scales",
    "pine_tar",
    "standing",
)
MODEL_BOARDS = 8
MODEL_ROOF_TIERS = 3
MATERIALS = ("stone", "wood", "tar")


def _roof():
    return load_ssis_reference("stave_roof")


def _advance(state: str, proposed: str) -> str:
    index = BUILD_ORDER.index(state)
    if index + 1 >= len(BUILD_ORDER) or BUILD_ORDER[index + 1] != proposed:
        raise ValueError(f"{proposed} is not the successor of {state}")
    return proposed


def simulate_stave_church() -> dict[str, Any]:
    """Walk the declared assembly. The horizontal axis is the step count."""
    roof = _roof()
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
    seams = MODEL_BOARDS - 1
    shallow = math.radians(roof.MODEL_SHALLOW_PITCH_DEG)
    steep = math.radians(roof.MODEL_STEEP_PITCH_DEG)
    return {
        "states": [frame["state"] for frame in frames],
        "frames": frames,
        "axis": "step",
        "timeline_printed": False,
        "final_progress": frames[-1]["progress"],
        "frame_corners": 4,
        "board_seams": seams,
        "uncovered_seams": 0,
        "roof_tiers": MODEL_ROOF_TIERS,
        "materials": MATERIALS,
        "shallow_snow_holds": not roof.snow_slides(shallow, roof.MODEL_MU_S),
        "steep_snow_slides": roof.snow_slides(steep, roof.MODEL_MU_S),
        "video_prints_pitch": roof.stave_roof_display_facts()["video_prints_pitch"],
        "animation_played": False,
        "last_state": frames[-1]["state"],
    }
