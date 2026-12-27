"""Still projections for the golden spiral (no animation)."""

from __future__ import annotations

import math

from . import guide_tables
from .golden_spiral_sim import sample_golden_spiral
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = guide_tables()["steps"]["golden_spiral"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def spiral_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="黄金螺旋（静止）", guide=guide, tabs=tabs)


def spiral_stages_board() -> list:
    cards = (
        {
            "id": "form",
            "title": "閉形式",
            "badge": "r",
            "lines": ["a exp(k θ)", "k = 2 ln(φ)/π", {"text": "幾何", "tone": "tip"}],
        },
        {
            "id": "quarter",
            "title": "四分の一回転",
            "badge": "φ",
            "lines": ["半径は φ 倍", "離散比", {"text": "受入", "tone": "tip"}],
        },
        {
            "id": "samples",
            "title": "標本",
            "badge": "θ",
            "lines": ["述べた格子", "SSIS 閉形式", {"text": "静止", "tone": "tip"}],
        },
        {
            "id": "not-damp",
            "title": "減衰ではない",
            "badge": "≠",
            "lines": ["エネルギー保存ではない", "減衰を止めない", {"text": "幾何のみ", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="黄金螺旋の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        caption="離散標本を静止で残す。螺旋の再生は書かない。theme: auto は Pages 側。",
        tags=("黄金螺旋", "幾何", "静止投影"),
    )


def quarter_turn_compare(res: dict | None = None) -> list:
    data = res if res is not None else sample_golden_spiral()
    first = data["quarter_checks"][0]
    return compare_records(
        title="四分の一回転の半径比",
        caption="左は始めの半径、右は π/2 後。比は φ。エネルギー保存ではない。",
        left={
            "label": "θ",
            "tone": "info",
            "verdict": "r(θ)",
            "metrics": {
                "θ / rad": first["theta_rad"],
                "半径": first["radius"],
            },
        },
        right={
            "label": "θ+π/2",
            "tone": "success",
            "verdict": "φ 倍",
            "metrics": {
                "θ / rad": first["theta_rad"] + 0.5 * math.pi,
                "半径": first["quarter_radius"],
                "比": first["ratio"],
            },
        },
    )


def spiral_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else sample_golden_spiral()
    start = data["samples"][0]
    quarter = data["samples"][4] if len(data["samples"]) > 4 else data["samples"][-1]
    return state_frames_records(
        {
            "始め": {
                "θ / rad": start["theta_rad"],
                "半径": start["radius"],
                "x": start["x"],
            },
            "四分の一回転": {
                "θ / rad": quarter["theta_rad"],
                "半径": quarter["radius"],
                "x": quarter["x"],
            },
        },
        title="黄金螺旋の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def spiral_label_bento(res: dict | None = None) -> list:
    data = res if res is not None else sample_golden_spiral()
    cases = {
        "受入": [{
            "step": 0,
            "phi": data["golden_ratio"],
            "k": data["growth_rate"],
            "err": data["max_quarter_ratio_err"],
        }],
    }
    panels = (
        {"id": "phi", "y": "phi", "label": "φ", "unit": "", "tone": "accent"},
        {"id": "k", "y": "k", "label": "成長率 k", "unit": ""},
        {"id": "err", "y": "err", "label": "四分の一回転比の誤差", "unit": ""},
    )
    return bento_records(cases, title="黄金螺旋の離散受入", panels=panels, columns=3)
