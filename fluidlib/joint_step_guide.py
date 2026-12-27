"""Still projections for the two joint steps (no animation)."""

from __future__ import annotations

from . import guide_tables
from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = guide_tables()["steps"]["joint_step"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def joint_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="関節の二次ステップ（静止）", guide=guide, tabs=tabs)


def joint_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "不足減衰": {
                "山 / 度": float(result["underdamped"]["peak_deg"]),
                "整定 / s": float(result["underdamped"]["settling_time_s"]),
            },
            "臨界減衰": {
                "山 / 度": float(result["critical"]["peak_deg"]),
                "整定 / s": float(result["critical"]["settling_time_s"]),
            },
        },
        title="二つの関節",
        unit="",
    )
