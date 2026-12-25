"""Still projections for the radiation-shield figure (no animation)."""

from __future__ import annotations

from . import guide_tables
from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = guide_tables()["steps"]["radiation_shield"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def radiation_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="放射線の遮蔽（静止）", guide=guide, tabs=tabs)


def radiation_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "鉛 0 cm": {"透過": float(result["lead_layers"][0]["transmission"])},
            "鉛 5 cm": {"透過": float(result["five_layer_transmission"])},
        },
        title="鉛の半価層",
    )
