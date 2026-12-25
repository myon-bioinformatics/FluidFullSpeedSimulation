"""Still projections for the twenty hydrogen orbitals (no animation)."""

from __future__ import annotations

from . import guide_tables
from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = guide_tables()["steps"]["hydrogen_orbital"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def hydrogen_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="水素軌道（静止）", guide=guide, tabs=tabs)


def hydrogen_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "赤道で消える": {
                "状態数": float(result["blank_count"]),
                "振幅": float(result["equatorial_blank_max"]),
            },
            "赤道に残る": {
                "状態数": float(result["kept_count"]),
                "振幅": float(result["equatorial_kept_min"]),
            },
        },
        title="赤道面の水素軌道",
    )
