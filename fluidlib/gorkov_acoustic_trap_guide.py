"""Still projections for Gor'kov acoustic-trap acceptance (no animation)."""

from __future__ import annotations

from fluidlib.gorkov_acoustic_trap_sim import simulate_gorkov_trap_axis
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

TRAP_STEPS = {
    "01 定在波": (
        "p ∝ cos(kz)、v ∝ sin(kz)（40 kHz）",
        "閉形式の振幅は SSIS gorkov_acoustic_trap_reference",
    ),
    "02 Gor'kov ポテンシャル": (
        "U = 2π R³ [(f₁/3) κ₀⟨|p|²⟩ − (f₂/2) ρ₀⟨|v|²⟩]",
        "微小粒子の時間平均力は −∇U",
    ),
    "03 ツインローブの罠": (
        "圧力ノード付近が U の極小（Marzo 流トラクター）",
        "離散格子で曲率と復元力を受け入れる",
    ),
    "04 役割分担": (
        "数学 → Aoi / 閉形式 → SSIS / 離散受入 → FFSS",
        "フェーズドアレイの動画再生は置かない",
    ),
}


def trap_lesson_records() -> list:
    return lesson_frames_records(TRAP_STEPS, title="音響トラクタービーム", guide=True)


def trap_stages_board() -> list:
    cards = (
        {
            "id": "wave",
            "title": "定在波",
            "badge": "40 kHz",
            "lines": ["p∝cos(kz)", "λ = c/f", {"text": "SSIS 波長", "tone": "tip"}],
        },
        {
            "id": "gorkov",
            "title": "Gor'kov",
            "badge": "U",
            "lines": ["圧力・速度の2次平均", "F = −∇U", {"text": "微小球近似", "tone": "tip"}],
        },
        {
            "id": "trap",
            "title": "罠",
            "badge": "min",
            "badge_tone": "success",
            "lines": ["ノードで U 極小", "オフセットで復元", {"text": "触らずに動かす", "tone": "tip"}],
        },
        {
            "id": "accept",
            "title": "受入",
            "badge": "FFSS",
            "lines": ["格子曲率 > 0", "復元積 < 0", {"text": "時間発展ソルバなし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="Gor'kov 罠のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="超音波トラクターの段階を静止カードに並べた。",
        tags=("音響", "Gor'kov"),
    )


def trap_numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_gorkov_trap_axis()
    return state_frames_records(
        {
            "罠中心": {
                "z/λ": round(data["trap_z_m"] / data["wavelength_m"], 6),
                "|F|": round(data["trap_force_abs_n"], 6),
                "曲率": round(data["curvature_at_trap"], 6),
                "復元積": round(data["restoring_product"], 6),
            },
            "参照帯": {
                "z/λ": 0.25,
                "|F|": round(data["closed_form_trap_force_abs_n"], 6),
                "曲率": round(data["curvature_at_trap"], 6),
                "復元積": round(data["restoring_product"], 6),
            },
        },
        title="Gor'kov 離散標本",
        unit="",
        guide=True,
    )


def trap_compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_gorkov_trap_axis()
    return compare_records(
        title="ノード罠の受入指標",
        caption="復元積が負・曲率が正ならトラクター受入。",
        left={
            "label": "罠（ノード）",
            "tone": "success",
            "verdict": "U 極小",
            "metrics": {
                "U": round(data["trap_potential_j"], 6),
                "|F|": round(data["trap_force_abs_n"], 6),
            },
        },
        right={
            "label": "復元検査",
            "tone": "info",
            "verdict": "F が中心向き",
            "metrics": {
                "復元積": round(data["restoring_product"], 6),
                "曲率": round(data["curvature_at_trap"], 6),
            },
        },
    )
