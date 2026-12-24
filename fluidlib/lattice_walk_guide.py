"""Still projections for lattice random-walk acceptance (no animation)."""

from __future__ import annotations

from fluidlib.lattice_walk_sim import compare_dimensions
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


STEPS = {
    "01 格子": (
        "原点から 2d 方向へ一歩",
        "歩幅は 1",
    ),
    "02 距離": (
        "各歩のあと原点からの距離を測る",
        "距離 0 が回帰",
    ),
    "03 除去": (
        "一度戻った粒子は残数から外す",
        "残数 + 回帰数 = 粒子数",
    ),
    "04 次元": (
        "同じ粒子数と歩数で 2 次元と 3 次元を比べる",
        "再生ループは置かない",
    ),
}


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
