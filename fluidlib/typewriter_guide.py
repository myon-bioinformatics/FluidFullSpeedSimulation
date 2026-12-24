"""Still projections for typewriter feed acceptance (no animation)."""

from __future__ import annotations

from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records, timeline_records
from fluidlib.typewriter_sim import type_text, validate_typewriter_result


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


def _verified(result: dict | None) -> dict:
    data = result if result is not None else type_text()
    validate_typewriter_result(data)
    return data


_METRICS = {"残り": "magazine", "装着": "seated", "列": "column"}


def numeric_frames(result: dict | None = None) -> list:
    """Project every observed state, in order, without sampling or interpolation."""
    data = _verified(result)
    states = [
        ("開始" if index == 0 else f"{index}文字目：{frame['letter']}",
         {label: frame[field] for label, field in _METRICS.items()})
        for index, frame in enumerate(data["frames"])
    ]
    # The existing frames component supports 2..8 panels per record.
    # Rebalance a final singleton, rather than duplicate or omit a state.
    groups = [states[start:start + 8] for start in range(0, len(states), 8)]
    if len(groups[-1]) == 1:
        groups[-1].insert(0, groups[-2].pop())
    return [record for group in groups for record in state_frames_records(
        dict(group), title="タイル枚数の収支", unit="", guide=True)]


def numeric_timeline(result: dict | None = None) -> list:
    """The same discrete grid as a DRAW chart and hand-stepped terminal records."""
    data = _verified(result)
    cases = {
        label: [{"step": frame["typed"], "value": frame[field]} for frame in data["frames"]]
        for label, field in _METRICS.items()
    }
    records = timeline_records(cases, y="value", label="タイル枚数・列番号", unit="", x_label="入力文字数")
    for series in records[0]["multi-series"]["series"]:
        series["mode"] = "markers"
    return records


def compare(result: dict | None = None) -> list:
    data = _verified(result)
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
