"""Still projections for the two joint steps (no animation)."""

from __future__ import annotations

from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = {
    "01 指令": ("どちらも 0 度から 90 度", "許容は ±2 度。自然振動数は 10 rad/s。"),
    "02 不足減衰": ("ζ = 0.3", "帯へは早い。山は 123.5 度。整定は遅い。"),
    "03 臨界減衰": ("ζ = 1", "行き過ぎはない。整定は 0.57 s。"),
    "04 静止": ("腕は動かさない", "早く着くことと早く終わることは別。"),
}


def joint_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="関節の二次ステップ（静止）", guide=guide, tabs=tabs)


def joint_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "不足減衰": {
                "山": float(result["underdamped"]["peak_deg"]),
                "整定": float(result["underdamped"]["settling_time_s"]),
            },
            "臨界減衰": {
                "山": float(result["critical"]["peak_deg"]),
                "整定": float(result["critical"]["settling_time_s"]),
            },
        },
        title="二つの関節",
        unit="",
    )
