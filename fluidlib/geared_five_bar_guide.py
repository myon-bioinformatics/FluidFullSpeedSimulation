"""Still projections for geared five-bar poses (no animation)."""

from __future__ import annotations

from fluidlib.geared_five_bar_sim import simulate_geared_five_bar
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

STEPS = {
    "01 同位相": (
        "歯車ずれ 0 歯 → ペンはほぼ直線",
        "左右対称で x≈0",
    ),
    "02 2〜6 歯": (
        "位相をずらすと葉・小さな輪・歪んだ8の字",
        "同じ五節・同じ歯車",
    ),
    "03 半周": (
        "8 歯 = 半回転 → きれいな8の字",
        "反対称が戻る",
    ),
    "04 役割分担": (
        "数学 → Aoi / 閉形式 → SSIS / 離散姿勢 → FFSS",
        "GIF 再生は置かない",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="歯車五節リンク", guide=True)


def stages_board() -> list:
    cards = (
        {
            "id": "gears",
            "title": "等歯車",
            "badge": "1:1",
            "lines": ["反対回転", "Δφ=2π n/N", {"text": "位相は歯ずれ", "tone": "tip"}],
        },
        {
            "id": "line",
            "title": "直線",
            "badge": "0",
            "lines": ["同位相", "|x| 最小", {"text": "上下のみ", "tone": "tip"}],
        },
        {
            "id": "eight",
            "title": "8の字",
            "badge": "N/2",
            "badge_tone": "success",
            "lines": ["半周ずれ", "|x| が広がる", {"text": "反対称", "tone": "tip"}],
        },
        {
            "id": "accept",
            "title": "受入",
            "badge": "FFSS",
            "lines": ["line_narrower", "端点コマのみ", {"text": "動力学なし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="歯車五節のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="歯ずれ位相ごとの姿勢を静止カードに並べた。",
        tags=("機構学", "リンク"),
    )


def numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_geared_five_bar()
    phases = data["phases"]
    return state_frames_records(
        {
            "0歯": {
                "max|x|": round(phases["0"]["max_abs_x_m"], 6),
                "y幅": round(phases["0"]["y_span_m"], 6),
            },
            "8歯": {
                "max|x|": round(phases["8"]["max_abs_x_m"], 6),
                "y幅": round(phases["8"]["y_span_m"], 6),
            },
        },
        title="五節ペンの端点",
        unit="m",
        guide=True,
    )


def compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_geared_five_bar()
    return compare_records(
        title="直線 vs 8の字",
        left={
            "label": "0 歯（直線）",
            "metrics": {"max|x|": round(data["max_abs_x_line_m"], 6)},
            "verdict": "accept" if data["line_narrower"] else "reject",
        },
        right={
            "label": "N/2 歯（8の字）",
            "metrics": {"max|x|": round(data["max_abs_x_eight_m"], 6)},
            "verdict": "accept" if data["line_narrower"] else "reject",
        },
        caption="同位相の細さ半周ずれの広がりを並べる。",
        unit="m",
    )
