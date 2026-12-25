"""Still projections for epicycle reconstruction (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.epicycle_fourier_sim import simulate_epicycle_fourier
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


LESSON_STEPS = guide_tables()["steps"]["epicycle_fourier"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="周転円と星の再現", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_epicycle_fourier()
    return state_frames_records(
        {
            "円 2": {"RMS誤差": data["rms_two"]},
            "円 8": {"RMS誤差": data["rms_eight"]},
            "円 32": {"RMS誤差": data["rms_thirty_two"]},
        },
        title="星の二乗平均平方根誤差（RMS）",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_epicycle_fourier()
    return compare_records(
        title="円を足した星",
        left={
            "label": "円 2",
            "metrics": {"RMS誤差": data["rms_two"]},
            "verdict": "accept" if data["error_falls"] else "reject",
        },
        right={
            "label": "円 32",
            "metrics": {"RMS誤差": data["rms_thirty_two"]},
            "verdict": "accept" if data["error_falls"] else "reject",
        },
        caption="円を足すと星の二乗平均平方根誤差（RMS）が減ることを受け入れる。",
    )
