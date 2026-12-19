"""Still projections for the taut-string Todai short (no animation).

Maps slack → taut impulse → after velocities → slack again onto portable
rich-Markdown records: numbered card-board, lesson frames, state frames, and
elastic vs common-velocity compare. Drawing stays with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .taut_string_sim import simulate_taut_string
from .timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

TAUT_STRING_STEPS = {
    "01 たるんだ糸": (
        "上球 m が速さ v1 で上昇、下球 3m は静止",
        "糸はまだ張っておらず、間隔は自然長より短い。",
    ),
    "02 ピンと張る": (
        "間隔が自然長に達した瞬間を弾性撃力（跳ね返り定数 1）",
        "運動量と力学的エネルギーを保存する撃力として扱う。",
    ),
    "03 直後の速さ": (
        "u1 = −v1/2、u2 = v1/2",
        "重心速度 v1/4 は変わらない。",
    ),
    "04 再びたるむ": (
        "直後は上球が下向き、下球が上向き",
        "間隔が縮むので糸は再びたるむ。",
    ),
}


def taut_string_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        TAUT_STRING_STEPS, title="糸がピンと張った瞬間", guide=guide, tabs=tabs)


def taut_string_stages_board() -> list:
    """Numbered construction poster for the four still stages."""
    cards = (
        {
            "id": "slack",
            "title": "たるんだ糸",
            "badge": "slack",
            "lines": [
                "上球 m が v1 で上昇",
                "下球 3m は静止",
                {"text": "間隔 < 自然長", "tone": "tip"},
            ],
        },
        {
            "id": "taut",
            "title": "ピンと張る",
            "badge": "e=1",
            "lines": [
                "弾性撃力",
                "運動量と KE を保存",
                {"text": "跳ね返り定数 1", "tone": "tip"},
            ],
        },
        {
            "id": "after",
            "title": "直後の速さ",
            "badge": "u",
            "badge_tone": "success",
            "lines": [
                "u1 = −v1/2",
                "u2 = v1/2",
                {"text": "重心は v1/4", "tone": "tip"},
            ],
        },
        {
            "id": "slack2",
            "title": "再びたるむ",
            "badge": "slack",
            "lines": [
                "上は下向き、下は上向き",
                "間隔が縮む",
                {"text": "撃力のあと", "tone": "tip"},
            ],
        },
    )
    return card_board_records(
        title="糸がピンと張った瞬間の段階",
        cards=cards,
        columns=4,
        numbered=True,
        legend=(
            {"key": "m", "label": "上球 m", "tone": "info", "mark": "m"},
            {"key": "3m", "label": "下球 3m", "tone": "warning", "mark": "3m"},
            {"key": "e", "label": "弾性撃力", "tone": "success", "mark": "1"},
        ),
        groups=(
            {"label": "張る前", "ids": ("slack", "taut")},
            {"label": "張ったあと", "ids": ("after", "slack2")},
        ),
        caption="短い動画の段階を静止カードに並べた。GIF 系列や再生ループは書かない。",
        tags=("東大2016", "糸", "保存則"),
    )


def restitution_compare(res: dict | None = None) -> list:
    """Elastic e=1 vs a common-velocity alternative that drops kinetic energy."""
    data = res if res is not None else simulate_taut_string(sample_count=0)
    return compare_records(
        title="弾性撃力と共通速度",
        caption="e=1 は KE を保つ。共通速度 v1/4 は運動量だけ合わせ、KE が減る。",
        left={
            "label": "弾性 e=1",
            "tone": "info",
            "verdict": "KE 保存",
            "metrics": {
                "u1": round(data["u1_mps"], 12),
                "u2": round(data["u2_mps"], 12),
                "KE": round(data["after"]["kinetic_energy_j"], 12),
            },
        },
        right={
            "label": "共通速度 v_cm",
            "tone": "warning",
            "verdict": "KE 減少",
            "metrics": {
                "u1": round(data["inelastic_u_mps"], 12),
                "u2": round(data["inelastic_u_mps"], 12),
                "KE": round(data["inelastic_kinetic_energy_j"], 12),
            },
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of acceptance metrics (shared checklist keys)."""
    data = res if res is not None else simulate_taut_string(sample_count=5)
    shared_before = {
        "上球の速さ": round(data["before"]["v1_mps"], 12),
        "下球の速さ": round(data["before"]["v2_mps"], 12),
        "運動量": round(data["before"]["momentum_kg_mps"], 12),
        "運動エネルギー": round(data["before"]["kinetic_energy_j"], 12),
        "重心速度": round(data["before"]["com_velocity_mps"], 12),
    }
    shared_after = {
        "上球の速さ": round(data["after"]["v1_mps"], 12),
        "下球の速さ": round(data["after"]["v2_mps"], 12),
        "運動量": round(data["after"]["momentum_kg_mps"], 12),
        "運動エネルギー": round(data["after"]["kinetic_energy_j"], 12),
        "重心速度": round(data["after"]["com_velocity_mps"], 12),
    }
    post = data["path"][data["taut_index"] + 1]
    slack_metrics = {
        "上球の速さ": round(post["v1_mps"], 12),
        "下球の速さ": round(post["v2_mps"], 12),
        "運動量": round(post["momentum_kg_mps"], 12),
        "運動エネルギー": round(post["kinetic_energy_j"], 12),
        "重心速度": round(post["com_velocity_mps"], 12),
    }
    return state_frames_records(
        {
            "張る直前": shared_before,
            "弾性撃力の直後": shared_after,
            "再びたるむ": slack_metrics,
        },
        title="糸の撃力の観測",
        unit="",
        guide=True,
        body="checklist",
    )
