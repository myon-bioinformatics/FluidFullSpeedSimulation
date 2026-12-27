"""Still projections for harmonic addition (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.harmonic_addition_sim import simulate_harmonic_addition
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


LESSON_STEPS = guide_tables()["steps"]["harmonic_addition"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="サインとコサインの合成", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_harmonic_addition()
    return state_frames_records(
        {
            "和": {
                "山": data["peak"],
                "角 / 度": data["peak_angle_deg"],
            },
            "3 と 4": {
                "山": data["weighted_peak"],
                "角 / 度": data["weighted_peak_angle_deg"],
            },
        },
        title="足した高さの山",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_harmonic_addition()
    return compare_records(
        title="和の山",
        left={
            "label": "サインとコサイン",
            "metrics": {"山": data["peak"]},
            "verdict": "accept" if data["peak_is_root_two"] else "reject",
        },
        right={
            "label": "3 と 4",
            "metrics": {"山": data["weighted_peak"]},
            "verdict": "accept" if data["weighted_is_five"] else "reject",
        },
        caption="同時のてっぺんの和 2 と 7 ではなく、√2 と 5 を受け入れる。",
    )
