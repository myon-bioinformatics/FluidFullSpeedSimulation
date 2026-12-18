"""Still projections for the vacuum Maxwell → c lesson (no animation).

Maps a travelling-wave demo to portable rich-Markdown records:
lesson frames, numbered card-board stages, wavelength compare, and
numeric state frames. Drawing stays with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .maxwell_vacuum_wave_sim import simulate_maxwell_vacuum_wave, vacuum_light_speed
from .timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

MAXWELL_C_STEPS = {
    "01 Faraday": (
        "∇×E = −∂B/∂t",
        "変わるする B は E を巻く（ファラデーの法則）。",
    ),
    "02 Ampère–Maxwell": (
        "∇×B = μ₀ε₀ ∂E/∂t（真空・電流なし）",
        "変化する E は B を巻く。変位電流が閉じた系を作る。",
    ),
    "03 回転を取る": (
        "∇×(∇×E) に Faraday と Ampère–Maxwell を代入",
        "∇·E = 0（電荷なし）を使い、∇²E = μ₀ε₀ ∂²E/∂t² を得る。",
    ),
    "04 波動方程式": (
        "∇²E⃗ = μ₀ε₀ ∂²E⃗/∂t²",
        "真空中の電場は波として伝わる。磁場も同じ速度。",
    ),
    "05 光速": (
        "c = 1/√(μ₀ε₀) ≈ 3.00×10⁸ m/s",
        "波長によらず位相速度は c。E と B は同位相・直交。",
    ),
}


def maxwell_c_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped derivation frames (no Motion carousel)."""
    return lesson_frames_records(
        MAXWELL_C_STEPS, title="光速は電磁気から出る", guide=guide, tabs=tabs)


def maxwell_c_stages_board() -> list:
    """Numbered construction poster matching the teaching beats."""
    cards = (
        {
            "id": "faraday",
            "title": "Faraday",
            "badge": "∇×E",
            "lines": [
                "∇×E = −∂B/∂t",
                "変化する B → E が巻く",
                {"text": "誘導の側", "tone": "tip"},
            ],
        },
        {
            "id": "ampere",
            "title": "Ampère–Maxwell",
            "badge": "∇×B",
            "lines": [
                "∇×B = μ₀ε₀ ∂E/∂t",
                "真空・電流なし",
                {"text": "変位電流の側", "tone": "tip"},
            ],
        },
        {
            "id": "curl",
            "title": "回転を重ねる",
            "badge": "∇·E=0",
            "lines": [
                "片方の curl に他方を代入",
                "電荷なしで発散を落とす",
                {"text": "波の形へ", "tone": "tip"},
            ],
        },
        {
            "id": "wave",
            "title": "波動方程式",
            "badge": "∇²",
            "lines": [
                "∇²E = μ₀ε₀ ∂²E/∂t²",
                "B も同じ速度",
                {"text": "真空の波", "tone": "tip"},
            ],
        },
        {
            "id": "c",
            "title": "光速",
            "badge": "完成",
            "badge_tone": "success",
            "lines": [
                "c = 1/√(μ₀ε₀)",
                "≈ 3.00×10⁸ m/s",
                {"text": "λ によらない", "tone": "tip"},
            ],
        },
    )
    return card_board_records(
        title="光速のつくりかた",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "e", "label": "電場 E", "tone": "info", "mark": "E"},
            {"key": "b", "label": "磁場 B", "tone": "warning", "mark": "B"},
            {"key": "c", "label": "伝播方向", "tone": "success", "mark": "→"},
        ),
        groups=(
            {"label": "法則", "ids": ("faraday", "ampere")},
            {"label": "導出", "ids": ("curl", "wave", "c")},
        ),
        caption="動画の段階を静止カードに並べた。波の中割りや再生ループは書かない。",
        tags=("電磁気", "真空", "光速"),
    )


def wavelength_compare(res: dict | None = None) -> list:
    """Two wavelengths share the same phase speed c (no swipe morph)."""
    data = res if res is not None else simulate_maxwell_vacuum_wave(sample_count=0)
    left_lam, right_lam = data["wavelengths_m"][0], data["wavelengths_m"][1]
    c = data["c_mps"]
    return compare_records(
        title="波長が違っても位相速度は同じ",
        caption="どちらの λ でも ω/k = 1/√(μ₀ε₀)。",
        left={
            "label": f"λ = {left_lam:g} m",
            "tone": "info",
            "verdict": "v = c",
            "metrics": {"位相速度": round(c, 3)},
        },
        right={
            "label": f"λ = {right_lam:g} m",
            "tone": "warning",
            "verdict": "v = c",
            "metrics": {"位相速度": round(c, 3)},
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of acceptance metrics (shared checklist keys)."""
    data = res if res is not None else simulate_maxwell_vacuum_wave(sample_count=5)
    c = data["c_mps"]
    states = {
        "定数から": {
            "c / m·s⁻¹": round(vacuum_light_speed(), 3),
            "|v−c| 最大": round(data["max_phase_speed_error"], 12),
            "|E/B−c|/c 最大": round(data["max_e_over_b_error"], 12),
            "|E−cB| 最大": round(data["max_phase_mismatch"], 12),
        },
        "全波長": {
            "c / m·s⁻¹": round(c, 3),
            "|v−c| 最大": round(data["max_phase_speed_error"], 12),
            "|E/B−c|/c 最大": round(data["max_e_over_b_error"], 12),
            "|E−cB| 最大": round(data["max_phase_mismatch"], 12),
        },
        "E∥ŷ B∥ẑ": {
            "c / m·s⁻¹": round(c, 3),
            "|v−c| 最大": round(data["max_phase_speed_error"], 12),
            "|E/B−c|/c 最大": round(data["max_e_over_b_error"], 12),
            "|E−cB| 最大": round(data["max_phase_mismatch"], 12),
        },
    }
    return state_frames_records(
        states, title="真空波の観測", unit="", guide=True, body="checklist")
