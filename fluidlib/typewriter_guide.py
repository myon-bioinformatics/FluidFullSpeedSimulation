"""Still projections for typewriter feed acceptance (no animation)."""

from __future__ import annotations

from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records
from fluidlib.typewriter_sim import type_text


STEPS = {
    "01 落下": (
        "キーを押すと文字タイルが落ちる",
        "時間は閉形式の自由落下",
    ),
    "02 回転": (
        "部品を通ると 90 度回る",
        "数学は辺の入れ替え",
    ),
    "03 装着": (
        "キーを離すとゴムがタイルを盤へ押す",
        "再生ループは置かない",
    ),
    "04 送り": (
        "1 文字ごとに盤が 1 マス進む",
        "残りのタイルと装着数の和は一定",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="文字タイルの送り", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else type_text()
    first = data["frames"][0]
    last = data["frames"][-1]
    return state_frames_records(
        {
            "開始": {
                "残り": first["magazine"],
                "装着": first["seated"],
                "列": first["column"],
            },
            "終了": {
                "残り": last["magazine"],
                "装着": last["seated"],
                "列": last["column"],
            },
        },
        title="タイル枚数の収支",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else type_text()
    return compare_records(
        title="タイル保存",
        left={
            "label": "残りと装着",
            "metrics": {"残り": data["magazine"], "装着": data["seated"]},
            "verdict": "accept" if data["conservation_ok"] else "reject",
        },
        right={
            "label": "開始枚数",
            "metrics": {"開始": data["magazine_start"]},
            "verdict": "accept" if data["conservation_ok"] else "reject",
        },
        caption="残り + 装着 = 開始枚数 を受け入れる。",
    )
