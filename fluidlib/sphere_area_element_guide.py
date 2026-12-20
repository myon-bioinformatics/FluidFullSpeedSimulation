"""Still projections for the spherical area element (no animation)."""

from __future__ import annotations

from .sphere_area_element_sim import discrete_sphere_area
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 辺": (
        "極方向の辺は r dθ、方位方向の辺は r sin θ dφ",
        "印刷されたパッチの二辺。球は回さない。",
    ),
    "02 面積要素": (
        "dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ",
        "閉形式の正本は SSIS sphere_surface_element_reference。",
    ),
    "03 離散和": (
        "述べた半径で dA を (θ, φ) 格子に足す",
        "和は 4 π r² に近づく。連続極限の証明ではない。",
    ),
    "04 表面積分": (
        "定数 f なら ∫∫ f dA = 4 π r² f",
        "印刷の積分表示はラベル。アニメーションはしない。",
    ),
}


def sphere_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="球面の面積要素（静止）", guide=guide, tabs=tabs)


def sphere_stages_board() -> list:
    cards = (
        {
            "id": "sides",
            "title": "二辺",
            "badge": "辺",
            "lines": ["r dθ", "r sin θ dφ", {"text": "印刷パッチ", "tone": "tip"}],
        },
        {
            "id": "element",
            "title": "面積要素",
            "badge": "dA",
            "lines": ["r² sin θ dθ dφ", "SSIS 閉形式", {"text": "幾何の静止", "tone": "tip"}],
        },
        {
            "id": "sum",
            "title": "離散和",
            "badge": "Σ",
            "lines": ["述べた半径", "4 π r² へ", {"text": "格子和", "tone": "tip"}],
        },
        {
            "id": "integral",
            "title": "表面積分",
            "badge": "∫",
            "lines": ["定数 f", "4 π r² f", {"text": "球は回さない", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="球面面積要素の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        caption="印刷パッチを静止カードに並べた。球の回転や GIF は書かない。theme: auto は Pages 側。",
        tags=("球面", "面積要素", "静止投影"),
    )


def discrete_vs_closed_compare(res: dict | None = None) -> list:
    data = res if res is not None else discrete_sphere_area()
    return compare_records(
        title="離散和と閉形式面積",
        caption="同じ述べた半径。左は dA の格子和、右は SSIS の 4 π r²。",
        left={
            "label": "離散和",
            "tone": "info",
            "verdict": "4 π r² へ",
            "metrics": {
                "半径": data["radius"],
                "離散面積": data["discrete_area"],
                "相対誤差": data["rel_area_err"],
            },
        },
        right={
            "label": "閉形式",
            "tone": "success",
            "verdict": "4 π r²",
            "metrics": {
                "半径": data["radius"],
                "閉形式面積": data["closed_form_area"],
                "相対誤差": 0.0,
            },
        },
    )


def sphere_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else discrete_sphere_area()
    mid = data["polar_rows"][len(data["polar_rows"]) // 2]
    pole = data["polar_rows"][0]
    return state_frames_records(
        {
            "極付近": {
                "θ": pole["theta"],
                "帯面積": pole["band_area"],
                "平行辺": pole["parallel_side_per_dphi"],
            },
            "赤道付近": {
                "θ": mid["theta"],
                "帯面積": mid["band_area"],
                "平行辺": mid["parallel_side_per_dphi"],
            },
        },
        title="球面パッチの静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def sphere_label_bento(res: dict | None = None) -> list:
    data = res if res is not None else discrete_sphere_area()
    cases = {
        "受入": [{
            "step": 0,
            "discrete": data["discrete_area"],
            "closed": data["closed_form_area"],
            "rel": data["rel_area_err"],
        }],
    }
    panels = (
        {"id": "discrete", "y": "discrete", "label": "離散面積", "unit": "", "tone": "accent"},
        {"id": "closed", "y": "closed", "label": "閉形式 4πr²", "unit": ""},
        {"id": "rel", "y": "rel", "label": "相対誤差", "unit": ""},
    )
    return bento_records(cases, title="面積の離散受入", panels=panels, columns=3)
