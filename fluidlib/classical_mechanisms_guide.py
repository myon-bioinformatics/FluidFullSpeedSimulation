"""Still projections for four classical mechanisms (no animation).

Maps a synchronised 2×2 mechanism gallery to ``card-board``, phase
``state_frames``, and grid/list ``layout_compare``. Kinematics live in
``classical_mechanisms_sim``; drawing stays with ascii_artist / PSWB.
"""

from __future__ import annotations

from .classical_mechanisms_sim import simulate_classical_mechanisms
from .timeline import (
    card_board_layout_compare_records,
    card_board_records,
    state_frames_records,
)

MECHANISM_CARDS = (
    {
        "id": "governor",
        "title": "交叉臂离心调速器",
        "badge": "調速",
        "lines": [
            "Crossed-arm centrifugal governor",
            "ボールが外へ → スリーブが上がる",
            {"text": "蒸気機関・旧い原動機の定速", "tone": "tip"},
        ],
    },
    {
        "id": "sector",
        "title": "扇形齿轮齿条曲柄盘",
        "badge": "往復",
        "lines": [
            "Crank-disk with toothed sector and rack",
            "回転 → 長い直線の往復",
            {"text": "旋盤送り・昇降送り", "tone": "tip"},
        ],
    },
    {
        "id": "treadle",
        "title": "脚踏曲柄飞轮",
        "badge": "踏板",
        "lines": [
            "Crank with treadle",
            "上下の踏み → フライホイール回転",
            {"text": "ミシン・足踏み砥石", "tone": "tip"},
        ],
    },
    {
        "id": "balance",
        "title": "差动称重梁",
        "badge": "てこ",
        "lines": [
            "Differential weighing beam",
            "滑りおもりでモーメントを合わせる",
            {"text": "てこ秤・配合秤", "tone": "tip"},
        ],
    },
)


def mechanisms_board(*, columns: int = 2) -> list:
    """2×2 numbered poster of the four teaching mechanisms."""
    return card_board_records(
        title="古典機構の四枚",
        cards=MECHANISM_CARDS,
        columns=columns,
        numbered=True,
        legend=(
            {"key": "link", "label": "可動リンク", "tone": "info", "mark": "◎"},
            {"key": "frame", "label": "固定枠", "tone": "neutral", "mark": "＃"},
            {"key": "weight", "label": "おもり", "tone": "warning", "mark": "●"},
            {"key": "pivot", "label": "支点", "tone": "success", "mark": "＋"},
        ),
        groups=(
            {"label": "回転⇔往復", "ids": ("governor", "sector", "treadle")},
            {"label": "釣り合い", "ids": ("balance",)},
        ),
        caption="同期ループの四枚を静止カードに並べた。中割りや再生は書かない。",
        tags=("機構学", "古典"),
    )


def mechanisms_layout_compare() -> list:
    """Grid and row boards without a morphing layout toggle."""
    return card_board_layout_compare_records(
        title="古典機構の四枚",
        cards=MECHANISM_CARDS,
        grid_columns=2,
        grid_label="格子",
        rows_label="縦並び",
        numbered=True,
        legend=(
            {"key": "link", "label": "可動リンク", "tone": "info", "mark": "◎"},
            {"key": "frame", "label": "固定枠", "tone": "neutral", "mark": "＃"},
            {"key": "weight", "label": "おもり", "tone": "warning", "mark": "●"},
            {"key": "pivot", "label": "支点", "tone": "success", "mark": "＋"},
        ),
        groups=(
            {"label": "回転⇔往復", "ids": ("governor", "sector", "treadle")},
            {"label": "釣り合い", "ids": ("balance",)},
        ),
        caption="格子と縦並びを両方残す。モーフしない。",
        tags=("機構学", "古典"),
    )


def mechanism_phase_frames(poses: dict | None = None) -> list:
    """One still ``frames`` pack per mechanism (endpoint poses only)."""
    data = poses if poses is not None else simulate_classical_mechanisms()
    packs = []
    packs.extend(state_frames_records(
        {
            "内寄せ": {
                "θ": round(data["governor"]["内寄せ"]["theta_rad"], 4),
                "スリーブ高さ": round(data["governor"]["内寄せ"]["sleeve_height_m"], 4),
                "ボール半径": round(data["governor"]["内寄せ"]["ball_radius_m"], 4),
            },
            "外開き": {
                "θ": round(data["governor"]["外開き"]["theta_rad"], 4),
                "スリーブ高さ": round(data["governor"]["外開き"]["sleeve_height_m"], 4),
                "ボール半径": round(data["governor"]["外開き"]["ball_radius_m"], 4),
            },
        },
        title="調速器の端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "ラック左": {
                "クランク": round(data["sector_rack"]["ラック左"]["crank_rad"], 4),
                "アーム": round(data["sector_rack"]["ラック左"]["arm_rad"], 4),
                "ラック": round(data["sector_rack"]["ラック左"]["rack_m"], 4),
            },
            "ラック右": {
                "クランク": round(data["sector_rack"]["ラック右"]["crank_rad"], 4),
                "アーム": round(data["sector_rack"]["ラック右"]["arm_rad"], 4),
                "ラック": round(data["sector_rack"]["ラック右"]["rack_m"], 4),
            },
        },
        title="扇形歯車とラックの端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "踏込み": {
                "踏板": round(data["treadle"]["踏込み"]["treadle_rad"], 4),
                "クランク": round(data["treadle"]["踏込み"]["crank_rad"], 4),
                "フライホイール": round(data["treadle"]["踏込み"]["flywheel_rad"], 4),
            },
            "戻り": {
                "踏板": round(data["treadle"]["戻り"]["treadle_rad"], 4),
                "クランク": round(data["treadle"]["戻り"]["crank_rad"], 4),
                "フライホイール": round(data["treadle"]["戻り"]["flywheel_rad"], 4),
            },
        },
        title="踏板クランクの端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "軽い荷": {
                "荷重": round(data["balance"]["軽い荷"]["load_n"], 4),
                "おもり位置": round(data["balance"]["軽い荷"]["rider_arm_m"], 4),
                "モーメント": round(data["balance"]["軽い荷"]["moment_n_m"], 4),
            },
            "重い荷": {
                "荷重": round(data["balance"]["重い荷"]["load_n"], 4),
                "おもり位置": round(data["balance"]["重い荷"]["rider_arm_m"], 4),
                "モーメント": round(data["balance"]["重い荷"]["moment_n_m"], 4),
            },
        },
        title="差動秤の端点",
        unit="",
        guide=True,
    ))
    return packs
