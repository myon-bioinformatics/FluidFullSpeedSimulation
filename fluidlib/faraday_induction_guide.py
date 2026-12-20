"""Still projections for Faraday induction panels (no animation).

Maps the six infographic panels onto existing rich-Markdown records.
Theme follows Pages ``theme: auto``. Drawing stays with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .faraday_induction_sim import simulate_faraday_induction
from .timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 磁束": (
        "Φ = BA cos θ",
        "θ=40° の表示は 0.76 BA。格子上で θ を標本する。",
    ),
    "02 Faraday": (
        "ε = −N dΦ/dt、N=8",
        "有限差分の dΦ/dt を閉形式の起電力と比べる。",
    ),
    "03 Lenz": (
        "dΦ/dt > 0 なら ε < 0",
        "符号はレンツ。静止磁石では ε=0。",
    ),
    "04 動く棒": (
        "ε = B L v、B=0.5 T、L=0.2 m",
        "離散 Δx/Δt を BLv と比べる。例は 2.20 m/s で 0.22 V。",
    ),
    "05 自己誘導": (
        "ε = −L dI/dt、L = μ₀ N² A / ℓ",
        "μ₀ は Maxwell 真空の正本。",
    ),
    "06 交流発電機": (
        "ε = NBA ω sin(ωt)",
        "ωt=72° の表示は 0.95 ε_max。",
    ),
}


def faraday_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        LESSON_STEPS, title="ファラデー誘導（静止）", guide=guide, tabs=tabs)


def faraday_stages_board() -> list:
    """Numbered construction poster for the six still panels."""
    cards = (
        {
            "id": "flux",
            "title": "磁束",
            "badge": "Φ",
            "lines": ["BA cos θ", "θ=40°", {"text": "表示 0.76 BA", "tone": "tip"}],
        },
        {
            "id": "faraday",
            "title": "Faraday",
            "badge": "N=8",
            "lines": ["ε=−N dΦ/dt", "有限差分", {"text": "閉形式は SSIS", "tone": "tip"}],
        },
        {
            "id": "lenz",
            "title": "Lenz",
            "badge": "符号",
            "lines": ["磁束の変化に逆らう", "静止なら 0", {"text": "dΦ/dt の符号", "tone": "tip"}],
        },
        {
            "id": "bar",
            "title": "動く棒",
            "badge": "BLv",
            "lines": ["0.5 T × 0.2 m", "Δx/Δt", {"text": "例 0.22 V", "tone": "tip"}],
        },
        {
            "id": "self",
            "title": "自己誘導",
            "badge": "L",
            "lines": ["−L dI/dt", "μ₀ N² A/ℓ", {"text": "模型の A と ℓ", "tone": "tip"}],
        },
        {
            "id": "ac",
            "title": "交流発電機",
            "badge": "sin",
            "lines": ["NBA ω sin(ωt)", "ωt=72°", {"text": "表示 0.95 ε_max", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="電磁誘導の六枚",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "flux", "label": "磁束", "tone": "info", "mark": "Φ"},
            {"key": "emf", "label": "起電力", "tone": "success", "mark": "ε"},
            {"key": "lenz", "label": "レンツ", "tone": "warning", "mark": "−"},
        ),
        groups=(
            {"label": "法則", "ids": ("flux", "faraday", "lenz")},
            {"label": "装置", "ids": ("bar", "self", "ac")},
        ),
        caption="六枚を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。",
        tags=("ファラデー", "誘導", "静止投影"),
    )


def fd_vs_closed_compare(res: dict | None = None) -> list:
    """Finite-difference emf vs vendored closed form (no swipe morph)."""
    data = res if res is not None else simulate_faraday_induction(sample_count=0)
    mid = data["path"][data["generator_steps"] // 4]
    return compare_records(
        title="有限差分の起電力と閉形式",
        caption=(
            f"刻み dt={data['dt_s']} s。中心差分の −N ΔΦ/Δt と "
            "SSIS の NBA ω sin(ωt) を比べる。"
        ),
        left={
            "label": "有限差分",
            "tone": "info",
            "verdict": "格子上の ΔΦ/Δt",
            "metrics": {
                "emf_v": round(mid["fd_emf_v"], 12),
                "dt_s": data["dt_s"],
            },
        },
        right={
            "label": "閉形式",
            "tone": "success",
            "verdict": "NBA ω sin(ωt)",
            "metrics": {
                "emf_v": round(mid["analytic_emf_v"], 12),
                "誤差_v": round(mid["fd_error_v"], 12),
            },
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of still-magnet, bar, and generator observations."""
    data = res if res is not None else simulate_faraday_induction(sample_count=5)
    return state_frames_records(
        {
            "静止磁石": {
                "emf_v": data["still_emf_v"],
                "lenz": float(data["still_lenz_sign"]),
                "N": data["n_turns"],
                "Φ_Wb": round(data["still_flux_wb"], 12),
            },
            "動く棒": {
                "emf_v": round(data["motional_example_v"], 12),
                "lenz": 0.0,
                "N": data["n_turns"],
                "Φ_Wb": round(data["still_flux_wb"], 12),
            },
            "発電機 72°": {
                "emf_v": round(data["panel_generator_emf_v"], 12),
                "lenz": float(data["rising_lenz_sign"]),
                "N": data["n_turns"],
                "Φ_Wb": round(data["panel_flux_wb"], 12),
            },
        },
        title="ファラデー誘導の観測",
        unit="",
        guide=True,
        body="checklist",
    )
