"""Still projections for the square-wave sum and heat modes (no animation)."""

from __future__ import annotations

from . import guide_tables
from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = guide_tables()["steps"]["fourier_square"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def fourier_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="方形波と熱モード（静止）", guide=guide, tabs=tabs)


def fourier_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "1 項": {"中央": float(result["partials"][0]["midpoint"])},
            "40 項": {"中央": float(result["forty_term_midpoint"])},
        },
        title="方形波の部分和",
    )
