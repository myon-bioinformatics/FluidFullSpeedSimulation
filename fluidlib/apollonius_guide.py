"""Still projections for Apollonius-circle acceptance (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.apollonius_sim import sample_apollonius
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


STEPS = guide_tables()["steps"]["apollonius"]["STEPS"]  # 📜 fluidlib/guide_tables.toon


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="アポロニウスの円", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else sample_apollonius()
    return state_frames_records(
        {
            "円": {
                "中心 / m": round(data["centre_m"], 6),
                "半径 / m": round(data["radius_m"], 6),
                "比の幅": data["ratio_spread"],
            },
            "直交": {
                "中心 / m": round(data["centre_m"], 6),
                "半径 / m": round(data["radius_m"], 6),
                "比の幅": data["orthogonal_gap_m2"],
            },
        },
        title="距離比の標本",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else sample_apollonius()
    return compare_records(
        title="比の保存",
        left={
            "label": "標本の比",
            "metrics": {"最小": data["ratio_min"], "最大": data["ratio_max"]},
            "verdict": "accept" if data["ratio_ok"] else "reject",
        },
        right={
            "label": "指定の比",
            "metrics": {"比": data["ratio"]},
            "verdict": "accept" if data["ratio_ok"] else "reject",
        },
        caption="円周上の距離比が一定であることを受け入れる。",
    )
