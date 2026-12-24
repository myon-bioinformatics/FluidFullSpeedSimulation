"""Still projections for Apollonius-circle acceptance (no animation)."""

from __future__ import annotations

from fluidlib.apollonius_sim import sample_apollonius
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


STEPS = {
    "01 比": (
        "2 点からの距離の比を一定にする",
        "比 1 は垂直二等分線",
    ),
    "02 円": (
        "比が 1 でなければ軌跡は円",
        "比を変えると中心と半径が変わる",
    ),
    "03 直交": (
        "2 点を通る円は軌跡と直交する",
        "再生ループは置かない",
    ),
    "04 標本": (
        "円周上の標本で比の幅を測る",
        "幅が残らなければ受け入れる",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="アポロニウスの円", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else sample_apollonius()
    return state_frames_records(
        {
            "円": {
                "中心": round(data["centre_m"], 6),
                "半径": round(data["radius_m"], 6),
                "比の幅": data["ratio_spread"],
            },
            "直交": {
                "中心": round(data["centre_m"], 6),
                "半径": round(data["radius_m"], 6),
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
