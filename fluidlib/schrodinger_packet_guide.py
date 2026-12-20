"""Still projections for the free Schrödinger packet (no animation, no audio)."""

from __future__ import annotations

from .schrodinger_packet_sim import simulate_schrodinger_packet
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 方程式": (
        "iħ ∂Ψ/∂t = -(ħ²/2m) ∂²Ψ/∂x²",
        "自由粒子。Klein-Gordon とは別の分散。",
    ),
    "02 確率密度": (
        "ρ(x,t)=|Ψ|²、∫ρ dx = 1",
        "位相は回る。全確率は 1 のまま。",
    ),
    "03 広がり": (
        "σ(t)=σ0 √(1+(t/(2 σ0²))²)、ħ=m=1",
        "開始ラベル 0.80、遅いコマのラベル 1.38。模型をその桁に合わせない。",
    ),
    "04 窓": (
        "x は -10.5 から 10.5",
        "3:2 ポリリズムは表示であり、シミュレーション入力ではない。",
    ),
}


def packet_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="自由 Schrödinger 波束（静止）", guide=guide, tabs=tabs)


def packet_stages_board() -> list:
    cards = (
        {
            "id": "eq",
            "title": "方程式",
            "badge": "Ψ",
            "lines": ["自由粒子", "ħ=m=1", {"text": "KG ではない", "tone": "tip"}],
        },
        {
            "id": "rho",
            "title": "確率密度",
            "badge": "ρ",
            "lines": ["|Ψ|²", "ノルム ≈ 1", {"text": "静止断面", "tone": "tip"}],
        },
        {
            "id": "width",
            "title": "広がり",
            "badge": "σ",
            "lines": ["幅が増える", "0.80 と 1.38 はラベル", {"text": "合わせ込みなし", "tone": "tip"}],
        },
        {
            "id": "window",
            "title": "窓",
            "badge": "x",
            "lines": ["-10.5 … 10.5", "ポリリズムは入力でない", {"text": "音声なし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="自由波束の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        caption="確率密度を静止で残す。波束の再生も 3:2 の音も書かない。theme: auto は Pages 側。",
        tags=("Schrödinger", "波束", "静止投影"),
    )


def start_vs_late_compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_schrodinger_packet()
    return compare_records(
        title="始めと遅い時刻の波束",
        caption="同じ x 窓。左は t=0、右は遅い標本。0.80 と 1.38 は動画ラベル。",
        left={
            "label": "始め",
            "tone": "info",
            "verdict": "狭い",
            "metrics": {
                "離散ノルム": data["start"]["discrete_norm"],
                "離散幅": data["start"]["discrete_width"],
                "動画ラベル σ": data["video_sigma_start_label"],
            },
        },
        right={
            "label": "遅い時刻",
            "tone": "warning",
            "verdict": "広がる",
            "metrics": {
                "離散ノルム": data["end"]["discrete_norm"],
                "離散幅": data["end"]["discrete_width"],
                "動画ラベル σ": data["video_sigma_end_label"],
            },
        },
    )


def packet_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_schrodinger_packet()
    return state_frames_records(
        {
            "始め": {
                "離散ノルム": data["start"]["discrete_norm"],
                "離散幅": data["start"]["discrete_width"],
                "動画ラベル": data["video_sigma_start_label"],
            },
            "遅い時刻": {
                "離散ノルム": data["end"]["discrete_norm"],
                "離散幅": data["end"]["discrete_width"],
                "動画ラベル": data["video_sigma_end_label"],
            },
        },
        title="波束の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def packet_label_bento(res: dict | None = None) -> list:
    data = res if res is not None else simulate_schrodinger_packet()
    cases = {
        "受入": [{
            "step": 0,
            "n0": data["start"]["discrete_norm"],
            "n1": data["end"]["discrete_norm"],
            "w1": data["end"]["discrete_width"],
        }],
    }
    panels = (
        {"id": "n0", "y": "n0", "label": "始めの離散ノルム", "unit": "", "tone": "accent"},
        {"id": "n1", "y": "n1", "label": "遅い離散ノルム", "unit": ""},
        {"id": "w1", "y": "w1", "label": "遅い離散幅", "unit": ""},
    )
    return bento_records(cases, title="ノルムと幅", panels=panels, columns=3)
