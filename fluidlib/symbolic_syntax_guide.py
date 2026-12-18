"""Still projections for Matheorems' Symbolic Syntax reel (no animation).

Maps the ten physics symbols to portable rich-Markdown records: lesson frames,
numbered card-board, proton/neutron charge compare, and numeric state frames.
Drawing stays with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .symbolic_syntax_sim import simulate_symbolic_syntax
from .timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

# Full ten-symbol catalog copy for docs / cards (not a single lesson carousel).
SYMBOLIC_SYNTAX_STEPS = {
    "01 L": (
        "L = T − V",
        "ラグランジアンは運動とポテンシャルの差。",
    ),
    "02 g": (
        "グルーオン 8 色・質量 0・スピン 1",
        "強い力のゲージ粒子。色の状態は 8。",
    ),
    "03 H": (
        "H = T + V",
        "ハミルトニアンは運動とポテンシャルの和。",
    ),
    "04 γ": (
        "c = 1/√(μ₀ε₀)",
        "光子の速さは真空定数から出る（Maxwell 正本）。",
    ),
    "05 ε₀": (
        "ε₀ ≈ 8.85×10⁻¹² F/m",
        "真空の誘電率。μ₀ と組んで光速を決める。",
    ),
    "06 W/Z": (
        "m_W ≈ 80.4 GeV、m_Z ≈ 91.2 GeV",
        "弱い力のゲージボソン。質量はレール表記。",
    ),
    "07 μ₀": (
        "μ₀ ≈ 1.26×10⁻⁶ N/A²",
        "真空の透磁率。ε₀ と組んで光速を決める。",
    ),
    "08 u/d": (
        "陽子 uud = +1、中性子 udd = 0",
        "クォーク電荷 2/3 と −1/3 の離散和。",
    ),
    "09 k": (
        "λ = 2π / k",
        "波数と波長は格子点上で互いに逆。",
    ),
    "10 Higgs": (
        "V(φ)=−½μ²φ²+¼λφ⁴、|φ|=√(μ²/λ)",
        "Mexican-hat の真空期待値を静止曲線で残す。",
    ),
}

# lesson_frames_records allows 2..8 steps — keep acceptance beats only.
LESSON_STEPS = {
    "01 十記号": (
        "L, g, H, γ, ε₀, W/Z, μ₀, u/d, k, Higgs",
        "リールの十記号を静止カードに並べる（再生ループなし）。",
    ),
    "02 力学 L/H": (
        "L = T − V、H = T + V",
        "同じ (T,V) 標本で差と和を数値バーとして残す。",
    ),
    "03 光速": (
        "c = 1/√(μ₀ε₀)",
        "光子の速さは Maxwell 正本へ委譲。|c−299792458| を受入。",
    ),
    "04 核子電荷": (
        "陽子 uud=+1、中性子 udd=0",
        "u=+2/3・d=−1/3 の離散和。電荷保存を compare で対比。",
    ),
    "05 波数": (
        "λ = 2π / k",
        "既存格子点だけで λk=2π。中割はしない。",
    ),
    "06 Higgs": (
        "V(φ)=−½μ²φ²+¼λφ⁴、VEV=√(μ²/λ)",
        "Mexican-hat を spatial 折れ線と ±VEV マーカーで残す。",
    ),
}


def symbolic_syntax_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel; ≤8 steps)."""
    return lesson_frames_records(
        LESSON_STEPS, title="The Symbolic Syntax（静止）", guide=guide, tabs=tabs)


def symbolic_syntax_stages_board() -> list:
    """Numbered construction poster for the ten reel symbols."""
    cards = (
        {
            "id": "L",
            "title": "Lagrangian",
            "badge": "L",
            "lines": ["L = T − V", "力学の差", {"text": "エネルギー差", "tone": "tip"}],
        },
        {
            "id": "g",
            "title": "gluon",
            "badge": "g",
            "lines": ["8 色・質量 0", "スピン 1", {"text": "強い力", "tone": "tip"}],
        },
        {
            "id": "Hmech",
            "title": "Hamiltonian",
            "badge": "H",
            "lines": ["H = T + V", "力学の和", {"text": "エネルギー和", "tone": "tip"}],
        },
        {
            "id": "gamma",
            "title": "photon",
            "badge": "γ",
            "lines": ["c = 1/√(μ₀ε₀)", "真空の光速", {"text": "Maxwell", "tone": "tip"}],
        },
        {
            "id": "eps0",
            "title": "permittivity",
            "badge": "ε₀",
            "lines": ["≈ 8.85×10⁻¹² F/m", "真空誘電率", {"text": "定数", "tone": "tip"}],
        },
        {
            "id": "WZ",
            "title": "weak bosons",
            "badge": "W/Z",
            "lines": ["m_W≈80.4 GeV", "m_Z≈91.2 GeV", {"text": "弱い力", "tone": "tip"}],
        },
        {
            "id": "mu0",
            "title": "permeability",
            "badge": "μ₀",
            "lines": ["≈ 1.26×10⁻⁶ N/A²", "真空透磁率", {"text": "定数", "tone": "tip"}],
        },
        {
            "id": "ud",
            "title": "quarks",
            "badge": "u/d",
            "lines": ["uud → +1", "udd → 0", {"text": "電荷保存", "tone": "tip"}],
        },
        {
            "id": "k",
            "title": "wavenumber",
            "badge": "k",
            "lines": ["λ = 2π/k", "格子点のみ", {"text": "波", "tone": "tip"}],
        },
        {
            "id": "Higgs",
            "title": "Higgs",
            "badge": "H",
            "badge_tone": "success",
            "lines": ["Mexican hat", "VEV = √(μ²/λ)", {"text": "自発的対称性の破れ", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="The Symbolic Syntax の十記号",
        cards=cards,
        columns=4,
        numbered=True,
        legend=(
            {"key": "mech", "label": "力学 L/H", "tone": "info", "mark": "L"},
            {"key": "em", "label": "真空 EM", "tone": "warning", "mark": "c"},
            {"key": "qcd", "label": "クォーク/Higgs", "tone": "success", "mark": "q"},
        ),
        groups=(
            {"label": "力学", "ids": ("L", "Hmech")},
            {"label": "ゲージ・定数", "ids": ("g", "gamma", "eps0", "WZ", "mu0")},
            {"label": "物質・波・Higgs", "ids": ("ud", "k", "Higgs")},
        ),
        caption="リールの十記号を静止カードに並べた。GIF 系列や再生ループは書かない。",
        tags=("Symbolic Syntax", "静止投影", "保存則"),
    )


def nucleon_charge_compare(res: dict | None = None) -> list:
    """Proton vs neutron net charge (no swipe morph)."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=0)
    return compare_records(
        title="核子の電荷和",
        caption="u=+2/3、d=−1/3。陽子 uud=+1、中性子 udd=0。",
        left={
            "label": "陽子 uud",
            "tone": "info",
            "verdict": "Q = +1",
            "metrics": {"電荷": round(data["proton_charge"], 12)},
        },
        right={
            "label": "中性子 udd",
            "tone": "warning",
            "verdict": "Q = 0",
            "metrics": {"電荷": round(data["neutron_charge"], 12)},
        },
    )


def energy_compare(res: dict | None = None) -> list:
    """L vs H on the first (T, V) sample."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=0)
    row = data["energy_bars"][0]
    return compare_records(
        title="L と H（同じ T, V）",
        caption="L = T − V、H = T + V。数値バーは静止状態。",
        left={
            "label": "Lagrangian",
            "tone": "info",
            "verdict": "T − V",
            "metrics": {"L": round(row["L"], 12), "T": round(row["T"], 12), "V": round(row["V"], 12)},
        },
        right={
            "label": "Hamiltonian",
            "tone": "warning",
            "verdict": "T + V",
            "metrics": {"H": round(row["H"], 12), "T": round(row["T"], 12), "V": round(row["V"], 12)},
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of acceptance metrics (shared checklist keys)."""
    data = res if res is not None else simulate_symbolic_syntax(sample_count=5)
    shared = {
        "記号数": data["catalog_count"],
        "|Q_p−1|": round(data["proton_charge_error"], 12),
        "|Q_n|": round(data["neutron_charge_error"], 12),
        "|λk−2π| 最大": round(data["max_lambda_k_residual"], 12),
        "|c−299792458|": round(data["c_error"], 9),
        "VEV 残差": round(data["higgs_vev_residual"], 12),
    }
    states = {
        "カタログと光速": dict(shared),
        "核子電荷": dict(shared),
        "波と Higgs": dict(shared),
    }
    return state_frames_records(
        states, title="Symbolic Syntax の観測", unit="", guide=True, body="checklist")
