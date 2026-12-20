"""Still projections for negative-Poisson lattice compression (no animation).

Maps the three labeled lattices onto existing rich-Markdown records.
Theme follows Pages ``theme: auto``. No deformation playback.
"""

from __future__ import annotations

from .negative_poisson_sim import simulate_negative_poisson
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 定義": (
        "印刷するポアソン比は横の変化 ÷ 縦の変化",
        "同じ圧縮ひずみで三つの標識模型を押す。",
    ),
    "02 広がる": (
        "菱形格子は縦を縮めると横が広がる",
        "印刷比は負。論文値の再現ではない。",
    ),
    "03 ほぼ不変": (
        "正方格子は幅を固定した模型",
        "横変化は文書化した格子では 0。",
    ),
    "04 細る": (
        "回転する正方形は縦と横が一緒に縮む",
        "広がる格子と細る格子を静止で比べる。",
    ),
    "05 外部ラベル": (
        "論文値 −2.711 と −1.897、データ数 965,736 は外部ラベル",
        "探索は再実行しない。3D 印刷は動画に無い。",
    ),
}


def poisson_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        LESSON_STEPS, title="負のポアソン比の離散圧縮（静止）", guide=guide, tabs=tabs)


def poisson_stages_board() -> list:
    """Numbered construction poster for the still claims."""
    cards = (
        {
            "id": "def",
            "title": "定義",
            "badge": "ΔW/ΔH",
            "lines": ["横÷縦", "同じひずみ", {"text": "印刷の約束", "tone": "tip"}],
        },
        {
            "id": "widen",
            "title": "広がる",
            "badge": "菱形",
            "lines": ["縦圧縮", "幅が増える", {"text": "模型", "tone": "tip"}],
        },
        {
            "id": "barely",
            "title": "ほぼ不変",
            "badge": "正方",
            "lines": ["幅固定", "横変化 0", {"text": "模型", "tone": "tip"}],
        },
        {
            "id": "thin",
            "title": "細る",
            "badge": "回転",
            "lines": ["縦も横も縮む", "広がると対比", {"text": "模型", "tone": "tip"}],
        },
        {
            "id": "paper",
            "title": "論文値",
            "badge": "外部",
            "lines": ["−2.711 / −1.897", "965,736", {"text": "模型結果ではない", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="負のポアソン比の五枚",
        cards=cards,
        columns=2,
        numbered=True,
        legend=(
            {"key": "model", "label": "模型", "tone": "info", "mark": "◇"},
            {"key": "paper", "label": "外部", "tone": "success", "mark": "※"},
        ),
        caption="五枚を静止カードに並べた。変形の再生も 3D 印刷も書かない。theme: auto は Pages 側。",
        tags=("ポアソン比", "格子", "静止投影"),
    )


def widen_vs_thin_compare(res: dict | None = None) -> list:
    """Widening versus thinning after the same compressive strain."""
    data = res if res is not None else simulate_negative_poisson()
    return compare_records(
        title="広がると細る",
        caption="同じ圧縮ひずみ。印刷比は横変化÷縦変化。論文値ではない。",
        left={
            "label": "広がる格子",
            "tone": "info",
            "verdict": "幅が増える",
            "metrics": {
                "ΔW": data["lattices"]["widen"]["delta_width"],
                "ΔH": data["lattices"]["widen"]["delta_height"],
                "工学ν": data["widen_engineering"],
            },
        },
        right={
            "label": "細る格子",
            "tone": "success",
            "verdict": "幅が減る",
            "metrics": {
                "ΔW": data["lattices"]["thin"]["delta_width"],
                "ΔH": data["lattices"]["thin"]["delta_height"],
                "工学ν": data["thin_engineering"],
            },
        },
    )


def poisson_table_frames(res: dict | None = None) -> list:
    """Still table rows as state frames."""
    data = res if res is not None else simulate_negative_poisson()
    return state_frames_records(
        {
            "広がる": {
                "幅": data["lattices"]["widen"]["final_width"],
                "印刷比": data["widen_ratio"],
                "論文A": data["paper_poisson_a"],
            },
            "ほぼ不変": {
                "幅": data["lattices"]["barely"]["final_width"],
                "印刷比": data["barely_ratio"],
                "論文A": data["paper_poisson_a"],
            },
            "細る": {
                "幅": data["lattices"]["thin"]["final_width"],
                "印刷比": data["thin_ratio"],
                "論文A": data["paper_poisson_a"],
            },
        },
        title="負のポアソン比の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def paper_label_bento(res: dict | None = None) -> list:
    """One-instant cards for model ratios and external paper labels."""
    data = res if res is not None else simulate_negative_poisson()
    cases = {
        "受入": [{
            "step": 0,
            "widen": data["widen_ratio"],
            "thin": data["thin_ratio"],
            "paper": data["paper_poisson_a"],
        }],
    }
    panels = (
        {"id": "widen", "y": "widen", "label": "広がる印刷比", "unit": "", "tone": "accent"},
        {"id": "thin", "y": "thin", "label": "細る印刷比", "unit": ""},
        {"id": "paper", "y": "paper", "label": "論文ラベル −2.711", "unit": ""},
    )
    return bento_records(cases, title="模型比と論文ラベル", panels=panels, columns=3)
