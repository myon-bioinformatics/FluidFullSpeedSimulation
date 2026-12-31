"""Still projections for rotation→line mechanisms (no animation).

Maps the Oldham / scissor / Hoeken / Cardan gallery to ``card-board``,
phase ``state_frames``, and grid/list ``layout_compare``.
"""

from __future__ import annotations

from . import guide_tables
from .rotation_line_mechanisms_sim import simulate_rotation_line_mechanisms
from .timeline import (
    card_board_layout_compare_records,
    card_board_records,
    state_frames_records,
)

MECHANISM_CARDS = guide_tables()["cards"]["rotation_line_mechanisms"]  # 📜 fluidlib/guide_tables.toon


def mechanisms_board(*, columns: int = 2) -> list:
    """2×2 numbered poster of the four rotation→line mechanisms."""
    return card_board_records(
        title="回転だけで直線を描く四枚",
        cards=MECHANISM_CARDS,
        columns=columns,
        numbered=True,
        legend=(
            {"key": "link", "label": "可動リンク", "tone": "info", "mark": "◎"},
            {"key": "frame", "label": "固定枠", "tone": "neutral", "mark": "＃"},
            {"key": "slide", "label": "滑り", "tone": "warning", "mark": "＝"},
            {"key": "point", "label": "追跡点", "tone": "success", "mark": "●"},
        ),
        groups=(
            {"label": "継手・伸縮", "ids": ("oldham", "scissor")},
            {"label": "直線機構", "ids": ("hoeken", "cardan")},
        ),
        caption="同期ループの四枚を静止カードに並べた。中割りや再生は書かない。",
        tags=("機構学", "回転→直線"),
    )


def mechanisms_layout_compare() -> list:
    """Grid and row boards without a morphing layout toggle."""
    return card_board_layout_compare_records(
        title="回転だけで直線を描く四枚",
        cards=MECHANISM_CARDS,
        grid_columns=2,
        grid_label="格子",
        rows_label="縦並び",
        numbered=True,
        legend=(
            {"key": "link", "label": "可動リンク", "tone": "info", "mark": "◎"},
            {"key": "frame", "label": "固定枠", "tone": "neutral", "mark": "＃"},
            {"key": "slide", "label": "滑り", "tone": "warning", "mark": "＝"},
            {"key": "point", "label": "追跡点", "tone": "success", "mark": "●"},
        ),
        groups=(
            {"label": "継手・伸縮", "ids": ("oldham", "scissor")},
            {"label": "直線機構", "ids": ("hoeken", "cardan")},
        ),
        caption="格子と縦並びを両方残す。モーフしない。",
        tags=("機構学", "回転→直線"),
    )


def mechanism_phase_frames(poses: dict | None = None) -> list:
    """One still ``frames`` pack per mechanism (endpoint poses only)."""
    data = poses if poses is not None else simulate_rotation_line_mechanisms()
    packs = []
    packs.extend(state_frames_records(
        {
            "位相0": {
                "入力角 / rad": round(data["oldham"]["位相0"]["crank_rad"], 4),
                "出力角 / rad": round(data["oldham"]["位相0"]["output_rad"], 4),
                "中間半径 / m": round(data["oldham"]["位相0"]["mid_radius_m"], 4),
            },
            "位相π/2": {
                "入力角 / rad": round(data["oldham"]["位相π/2"]["crank_rad"], 4),
                "出力角 / rad": round(data["oldham"]["位相π/2"]["output_rad"], 4),
                "中間半径 / m": round(data["oldham"]["位相π/2"]["mid_radius_m"], 4),
            },
        },
        title="Oldham 継手の端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "低い": {
                "開角 / rad": round(data["scissor"]["低い"]["open_rad"], 4),
                "高さ / m": round(data["scissor"]["低い"]["height_m"], 4),
                "底辺 / m": round(data["scissor"]["低い"]["base_span_m"], 4),
            },
            "高い": {
                "開角 / rad": round(data["scissor"]["高い"]["open_rad"], 4),
                "高さ / m": round(data["scissor"]["高い"]["height_m"], 4),
                "底辺 / m": round(data["scissor"]["高い"]["base_span_m"], 4),
            },
        },
        title="シザーリフトの端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "位相−": {
                "クランク / rad": round(data["hoeken"]["位相−"]["crank_rad"], 4),
                "接点x / m": round(data["hoeken"]["位相−"]["coupler_x_m"], 4),
                "接点y / m": round(data["hoeken"]["位相−"]["coupler_y_m"], 4),
            },
            "位相＋": {
                "クランク / rad": round(data["hoeken"]["位相＋"]["crank_rad"], 4),
                "接点x / m": round(data["hoeken"]["位相＋"]["coupler_x_m"], 4),
                "接点y / m": round(data["hoeken"]["位相＋"]["coupler_y_m"], 4),
            },
        },
        title="Hoeken の端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "左端": {
                "転がり角 / rad": round(data["cardan"]["左端"]["roll_rad"], 4),
                "x / m": round(data["cardan"]["左端"]["x_m"], 4),
                "直径ずれ / m": round(data["cardan"]["左端"]["dev_from_diameter_m"], 12),
            },
            "右端": {
                "転がり角 / rad": round(data["cardan"]["右端"]["roll_rad"], 4),
                "x / m": round(data["cardan"]["右端"]["x_m"], 4),
                "直径ずれ / m": round(data["cardan"]["右端"]["dev_from_diameter_m"], 12),
            },
        },
        title="Cardan の端点",
        unit="",
        guide=True,
    ))
    return packs
