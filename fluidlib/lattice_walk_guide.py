"""Still projections for lattice random-walk acceptance (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.lattice_walk_sim import compare_dimensions
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


STEPS = guide_tables()["steps"]["lattice_walk"]["STEPS"]  # 📜 fluidlib/guide_tables.toon


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="格子ランダムウォーク", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else compare_dimensions()
    plane = data["plane"]["frames"]
    space = data["space"]["frames"]
    return state_frames_records(
        {
            "2次元 2歩": {
                "残数": plane[2]["remaining"],
                "回帰": plane[2]["returned"],
                "二乗平均": round(plane[2]["mean_square_m2"], 6),
            },
            "2次元 20歩": {
                "残数": plane[20]["remaining"],
                "回帰": plane[20]["returned"],
                "二乗平均": round(plane[20]["mean_square_m2"], 6),
            },
            "3次元 20歩": {
                "残数": space[20]["remaining"],
                "回帰": space[20]["returned"],
                "二乗平均": round(space[20]["mean_square_m2"], 6),
            },
        },
        title="回帰で減る残数",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else compare_dimensions()
    return compare_records(
        title="残数の保存",
        left={
            "label": "2次元",
            "metrics": {
                "残数": data["plane"]["remaining"],
                "回帰": data["plane"]["returned"],
            },
            "verdict": "accept" if data["plane"]["conservation_ok"] else "reject",
        },
        right={
            "label": "3次元",
            "metrics": {
                "残数": data["space"]["remaining"],
                "回帰": data["space"]["returned"],
            },
            "verdict": "accept" if data["space"]["conservation_ok"] else "reject",
        },
        caption="残数 + 回帰数 = 粒子数 を受け入れる。",
    )
