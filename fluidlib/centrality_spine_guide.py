"""Still projections for the centrality spine model (no animation)."""

from __future__ import annotations

from fluidlib.centrality_spine_sim import simulate_centrality_spine
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


LESSON_STEPS = {
    "01 模型": (
        "二つの三角を橋でつなぐ",
        "ハブと孤立点も置く",
    ),
    "02 評価": (
        "媒介中心性は ONTO が計算する",
        "次数の上位とは一致しない",
    ),
    "03 読む順": (
        "上位を同点ごと直線に並べる",
        "その直線は辺ではない",
    ),
    "04 経路": (
        "上位のあいだは模型の最短経路",
        "図は再生しない",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="中心性の上位と最短経路", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_centrality_spine()
    return state_frames_records(
        {
            "読む順": {"件数": data["graphs"], "辺": data["cases"][0]["edges"]},
            "最短経路": {"件数": data["cases"][-1]["path_length"], "辺": data["cases"][-1]["edges"]},
        },
        title="上位の読む順と経路",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_centrality_spine()
    return compare_records(
        title="直線と経路",
        left={
            "label": "読む順",
            "metrics": {"上位": data["graphs"]},
            "verdict": "accept" if data["accepted"] else "reject",
        },
        right={
            "label": "最短経路",
            "metrics": {"歩数": data["cases"][-1]["path_length"]},
            "verdict": "accept" if data["path_ok"] else "reject",
        },
        caption="読む順の直線は辺にしない。経路の各歩だけを模型の辺として受け入れる。",
    )
