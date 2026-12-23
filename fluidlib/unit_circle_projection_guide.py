"""Still projections for unit-circle sin/cos separation (no animation).

Independent panels for the circle, cos(θ), and sin(θ); hand-stepped θ frames;
card-board construction; layout compare of the three views. 3D helix timeline
is a DRAgoWing ``spatial`` figure record (``dims=3``) — not a custom WebGL
player.
"""

from __future__ import annotations

import math

from fluidlib.timeline import (
    card_board_layout_compare_records,
    card_board_records,
    lesson_frames_records,
    state_frames_records,
)
from fluidlib.unit_circle_projection_sim import (
    circle_spatial_record,
    cos_spatial_record,
    helix_spatial_record,
    sin_spatial_record,
    simulate_unit_circle_projection,
)

UC_STEPS = {
    "01 単位円": (
        "半径 1 の円上の点 (cos θ, sin θ)",
        "※半径を1としたとき。",
    ),
    "02 コサイン = 横": (
        "x(θ) = cos θ を θ 軸に独立描画",
        "床面への影（横方向）。",
    ),
    "03 サイン = 高さ": (
        "y(θ) = sin θ を θ 軸に独立描画",
        "壁面への影（高さ方向）。",
    ),
    "04 3D タイムライン": (
        "螺旋 (cos θ, sin θ, θ)",
        "描画は DRAgoWing の spatial_figure（自作 3D エンジンは置かない）。",
    ),
}


def uc_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        UC_STEPS, title="単位円と sin / cos の分離", guide=guide, tabs=tabs)


def uc_stages_board() -> list:
    cards = (
        {
            "id": "circle",
            "title": "円",
            "badge": "単位円",
            "lines": [
                "(cos θ, sin θ)",
                "半径 1",
                {"text": "独立パネルで描く", "tone": "tip"},
            ],
        },
        {
            "id": "cos",
            "title": "コサイン",
            "badge": "横",
            "lines": [
                "x = cos θ",
                "θ を横軸に",
                {"text": "床への影", "tone": "tip"},
            ],
        },
        {
            "id": "sin",
            "title": "サイン",
            "badge": "高さ",
            "lines": [
                "y = sin θ",
                "θ を横軸に",
                {"text": "壁への影", "tone": "tip"},
            ],
        },
        {
            "id": "helix",
            "title": "螺旋",
            "badge": "3D",
            "badge_tone": "success",
            "lines": [
                "(cos, sin, θ)",
                "x:y:z = 1:1:1.6",
                {"text": "DRAgoWing spatial", "tone": "tip"},
            ],
        },
    )
    return card_board_records(
        title="単位円投影のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="円・cos・sin は独立描写。3D は DRAgoWing に渡す図形記録だけを持つ。",
        tags=("三角関数", "単位円"),
    )


def independent_spatial_panels(res: dict | None = None) -> list:
    """Circle / cos / sin as three separate spatial stills."""
    pack = res if res is not None else simulate_unit_circle_projection()
    return [
        {"spatial": circle_spatial_record(pack)},
        {"spatial": cos_spatial_record(pack)},
        {"spatial": sin_spatial_record(pack)},
    ]


def independent_layout_compare(res: dict | None = None) -> list:
    """Grid/list compare of the three independent views."""
    pack = res if res is not None else simulate_unit_circle_projection()
    return card_board_layout_compare_records(
        title="円 / cos / sin（独立描写）",
        cards=(
            {
                "id": "circle",
                "title": "円",
                "badge": "xy",
                "lines": [
                    "x=cos θ",
                    "y=sin θ",
                    {"text": "閉じた折れ線", "tone": "tip"},
                ],
            },
            {
                "id": "cos",
                "title": "コサイン",
                "badge": "横",
                "lines": [
                    "θ → cos θ",
                    "床面の影",
                    {"text": "独立パネル", "tone": "tip"},
                ],
            },
            {
                "id": "sin",
                "title": "サイン",
                "badge": "高さ",
                "lines": [
                    "θ → sin θ",
                    "壁面の影",
                    {"text": "独立パネル", "tone": "tip"},
                ],
            },
        ),
        caption=f"samples={pack['samples']} turns={pack['turns']}（空間図は別 TOON）",
    )


def theta_state_frames(res: dict | None = None) -> list:
    """Hand-stepped θ landmarks as shared-metric state frames."""
    pack = res if res is not None else simulate_unit_circle_projection()
    # Pick angles near 0, π/2, π, 3π/2, 2π within the first turn.
    targets = (0.0, math.pi / 2, math.pi, 3 * math.pi / 2, 2 * math.pi)
    states = {}
    for target in targets:
        k = min(range(pack["samples"]), key=lambda i: abs(pack["theta"][i] - target))
        label = f"θ≈{target:.2f}"
        states[label] = {
            "cos": round(pack["cos"][k], 6),
            "sin": round(pack["sin"][k], 6),
            "r²": round(pack["cos"][k] ** 2 + pack["sin"][k] ** 2, 6),
        }
    return state_frames_records(
        states,
        title="θ 標本（手送り）",
        guide=True,
    )


def residual_summary(res: dict | None = None) -> dict:
    pack = res if res is not None else simulate_unit_circle_projection()
    return {
        "unit_circle_error": pack["unit_circle_error"],
        "landmark_error": pack["landmark_error"],
        "helix_xy_error": pack["helix_xy_error"],
    }


def helix_figure_record(res: dict | None = None) -> dict:
    """DRAgoWing ``dragowing-figure`` record ``{kind, args}`` of the 3D helix timeline."""
    return {"kind": "spatial", "args": helix_spatial_record(res)}
