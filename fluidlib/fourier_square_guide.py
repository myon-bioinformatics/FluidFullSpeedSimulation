"""Still projections for the square-wave sum and heat modes (no animation)."""

from __future__ import annotations

from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = {
    "01 奇数次": ("方形波は奇数次だけ", "第 1 項は (4/pi) sin theta。"),
    "02 部分和": ("項を足すと中央が 1 に近づく", "40 項の値を静止で残す。"),
    "03 熱": ("同じ正弦モードが熱方程式を解く", "モード 2 はモード 1 より速く減る。"),
    "04 静止": ("円の回転は再生しない", "既存の熱の差分と閉形式を比べる。"),
}


def fourier_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="方形波と熱モード（静止）", guide=guide, tabs=tabs)


def fourier_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "1 項": {"中央": float(result["partials"][0]["midpoint"])},
            "40 項": {"中央": float(result["forty_term_midpoint"])},
        },
        title="方形波の部分和",
    )
