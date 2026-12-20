"""Still projections for AFIR-style model descent (no DFT, no animation)."""

from __future__ import annotations

from .afir_model_sim import simulate_afir_model
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 模型": (
        "SSIS の二重井戸 E(x)=B(x²−1)² に線形バイアス αx を足す",
        "DFT は走らせない。動画の eV は表示ラベル。",
    ),
    "02 傾ける": (
        "人工の力は地形を傾けるのと同じ",
        "α が臨界を超えると反応物側から下りられる。",
    ),
    "03 降下": (
        "離散の勾配降下で傾いた障壁を下る",
        "弱いバイアスでは反応物側に戻る。",
    ),
    "04 力を外す": (
        "バイアスを外すと模型の峠 B が戻る",
        "2.1 eV と 1.2 eV は動画ラベルであり模型障壁ではない。",
    ),
}


def afir_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="AFIR 模型の離散降下（静止）", guide=guide, tabs=tabs)


def afir_stages_board() -> list:
    cards = (
        {
            "id": "model",
            "title": "模型",
            "badge": "E(x)",
            "lines": ["二重井戸", "SSIS 閉形式", {"text": "DFT なし", "tone": "tip"}],
        },
        {
            "id": "tilt",
            "title": "傾ける",
            "badge": "αx",
            "lines": ["人工の力", "下り坂", {"text": "模型", "tone": "tip"}],
        },
        {
            "id": "descent",
            "title": "降下",
            "badge": "∇",
            "lines": ["離散ステップ", "臨界超えで越える", {"text": "静止", "tone": "tip"}],
        },
        {
            "id": "unbias",
            "title": "力を外す",
            "badge": "B",
            "lines": ["峠が戻る", "動画 eV はラベル", {"text": "合わせ込みなし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="AFIR 模型の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        legend=(
            {"key": "model", "label": "模型", "tone": "info", "mark": "∩"},
            {"key": "video", "label": "動画", "tone": "success", "mark": "※"},
        ),
        caption="四枚を静止カードに並べた。分子の再生も DFT も書かない。theme: auto は Pages 側。",
        tags=("AFIR", "模型", "静止投影"),
    )


def tilted_vs_unbiased_compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_afir_model()
    return compare_records(
        title="傾けた障壁と外した障壁",
        caption="同じ模型座標。左は線形バイアスあり、右はバイアスなし。動画の eV ではない。",
        left={
            "label": "傾けた障壁",
            "tone": "info",
            "verdict": "降下で越える",
            "metrics": {
                "α": data["strong"]["linear_bias"],
                "終点 x": data["strong"]["terminal_x"],
            },
        },
        right={
            "label": "外した障壁",
            "tone": "success",
            "verdict": "模型の峠",
            "metrics": {
                "B": data["model_barrier"],
                "動画 2.1 eV": data["video_one_water_ev"],
            },
        },
    )


def afir_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_afir_model()
    return state_frames_records(
        {
            "傾ける": {
                "終点 x": data["strong"]["terminal_x"],
                "模型障壁": data["model_barrier"],
                "動画 eV": data["video_one_water_ev"],
            },
            "弱い力": {
                "終点 x": data["weak"]["terminal_x"],
                "模型障壁": data["model_barrier"],
                "動画 eV": data["video_one_water_ev"],
            },
            "力を外す": {
                "終点 x": data["strong"]["min_x"],
                "模型障壁": data["unbiased_barrier_on_scan"],
                "動画 eV": data["video_two_water_ev"],
            },
        },
        title="AFIR 模型の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def afir_label_bento(res: dict | None = None) -> list:
    data = res if res is not None else simulate_afir_model()
    cases = {
        "受入": [{
            "step": 0,
            "barrier": data["model_barrier"],
            "video_hi": data["video_one_water_ev"],
            "video_lo": data["video_two_water_ev"],
        }],
    }
    panels = (
        {"id": "barrier", "y": "barrier", "label": "模型障壁 B", "unit": "", "tone": "accent"},
        {"id": "hi", "y": "video_hi", "label": "動画 2.1 eV", "unit": "eV"},
        {"id": "lo", "y": "video_lo", "label": "動画 1.2 eV", "unit": "eV"},
    )
    return bento_records(cases, title="模型障壁と動画ラベル", panels=panels, columns=3)
