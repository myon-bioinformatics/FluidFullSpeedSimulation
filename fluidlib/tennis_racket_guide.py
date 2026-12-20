"""Still projections for tennis-racket intermediate-axis acceptance (no animation).

Maps ω and tilt stills onto existing rich-Markdown records.
Theme follows Pages ``theme: auto``. Drawing stays with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .tennis_racket_sim import simulate_tennis_racket
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 軸写像": (
        "動画の軸1/2/3 は SSIS の (p,q,r) と (Ix,Iy,Iz)",
        "軸1 は横棒で安定、軸2 は中間で不安定、軸3 は柄で安定。",
    ),
    "02 保存": (
        "トルクなしでは |L| と回転エネルギーが残る",
        "文書化した許容で離散軌道を受け入れる。",
    ),
    "03 中間軸": (
        "軸2 まわりの自転は模型の小さな nudge で ω2 が反転する",
        "1% nudge は動画に印刷されない模型値。",
    ),
    "04 安定軸": (
        "軸1 と軸3 の自転は初期軸の近くに留まる",
        "傾きは保存された L 方向との角。",
    ),
    "05 反転間隔": (
        "測定した反転間隔を印刷 1.7 s と比べる",
        "模型を 1.7 s に合わせていない。λ の印刷 6.5 も照合だけ。",
    ),
}


def tennis_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        LESSON_STEPS, title="テニスラケットの中間軸（静止）", guide=guide, tabs=tabs)


def tennis_stages_board() -> list:
    """Numbered construction poster for the still claims."""
    cards = (
        {
            "id": "map",
            "title": "軸写像",
            "badge": "pqr",
            "lines": ["ω1=p, I1=Ix", "ω2=q, I2=Iy", {"text": "ω3=r, I3=Iz", "tone": "tip"}],
        },
        {
            "id": "conserve",
            "title": "保存",
            "badge": "|L|",
            "lines": ["|L| と回転 KE", "RK4 格子", {"text": "許容は文書化", "tone": "tip"}],
        },
        {
            "id": "mid",
            "title": "中間軸",
            "badge": "不安定",
            "lines": ["軸2 が反転", "傾き 0°→180°", {"text": "nudge は模型", "tone": "tip"}],
        },
        {
            "id": "stable",
            "title": "安定軸",
            "badge": "1 と 3",
            "lines": ["初期軸の近く", "λ 成長なし", {"text": "最小と最大", "tone": "tip"}],
        },
        {
            "id": "claim",
            "title": "印刷照合",
            "badge": "1.7 s",
            "lines": ["測定間隔を記録", "6.5 s⁻¹ も照合", {"text": "強制しない", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="テニスラケットの五枚",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "map", "label": "軸写像", "tone": "info", "mark": "ω"},
            {"key": "flip", "label": "反転", "tone": "warning", "mark": "2"},
            {"key": "keep", "label": "保存", "tone": "success", "mark": "L"},
        ),
        groups=(
            {"label": "模型", "ids": ("map", "conserve")},
            {"label": "主張", "ids": ("mid", "stable", "claim")},
        ),
        caption="五枚を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。",
        tags=("テニスラケット", "中間軸", "静止投影"),
    )


def stable_vs_intermediate_compare(res: dict | None = None) -> list:
    """Stable axis-1 spin vs intermediate axis-2 spin (no swipe morph)."""
    data = res if res is not None else simulate_tennis_racket(sample_count=0)
    return compare_records(
        title="安定軸と中間軸",
        caption=(
            "同じ I と 2 turns/s。軸1 は傾きが小さく、軸2 は ω2 が反転して傾きが約 180° まで行く。"
        ),
        left={
            "label": "軸1（安定）",
            "tone": "success",
            "verdict": "初期軸の近く",
            "metrics": {
                "max_tilt_deg": round(data["axis1_max_tilt_deg"], 6),
                "max_|L|_err": data["stable_1"]["max_l_error"],
            },
        },
        right={
            "label": "軸2（中間）",
            "tone": "warning",
            "verdict": "ω2 が反転",
            "metrics": {
                "max_tilt_deg": round(data["axis2_max_tilt_deg"], 6),
                "mean_flip_s": round(data["mean_flip_interval_s"], 6),
            },
        },
    )


def omega_tilt_frames(res: dict | None = None) -> list:
    """Guide frames of ω and tilt at start, first reverse, and a later still."""
    data = res if res is not None else simulate_tennis_racket(sample_count=5)
    path = data["intermediate"]["path"]
    first_flip_t = data["intermediate"]["omega2_sign_changes_s"][0]
    flip_row = min(path, key=lambda row: abs(row["time_s"] - first_flip_t))
    late = path[min(len(path) - 1, int(round(1.5 / data["dt_s"])))]
    start = path[0]
    return state_frames_records(
        {
            "始点": {
                "ω2": round(start["omega2_rad_s"], 6),
                "tilt2_deg": round(start["tilt2_deg"], 6),
                "tilt1_deg": round(start["tilt1_deg"], 6),
            },
            "初回反転": {
                "ω2": round(flip_row["omega2_rad_s"], 6),
                "tilt2_deg": round(flip_row["tilt2_deg"], 6),
                "tilt1_deg": round(flip_row["tilt1_deg"], 6),
            },
            "t=1.5 s": {
                "ω2": round(late["omega2_rad_s"], 6),
                "tilt2_deg": round(late["tilt2_deg"], 6),
                "tilt1_deg": round(late["tilt1_deg"], 6),
            },
        },
        title="中間軸の ω と傾き",
        unit="",
        guide=True,
        body="checklist",
    )


def residual_bento(res: dict | None = None) -> list:
    """One-instant residual cards for |L| and rotational energy."""
    data = res if res is not None else simulate_tennis_racket(sample_count=0)
    cases = {
        "軸2": [{
            "step": 0,
            "l_err": data["intermediate"]["max_l_error"],
            "ke_err": data["intermediate"]["max_ke_error"],
            "tilt": data["axis2_max_tilt_deg"],
        }],
        "軸1": [{
            "step": 0,
            "l_err": data["stable_1"]["max_l_error"],
            "ke_err": data["stable_1"]["max_ke_error"],
            "tilt": data["axis1_max_tilt_deg"],
        }],
        "軸3": [{
            "step": 0,
            "l_err": data["stable_3"]["max_l_error"],
            "ke_err": data["stable_3"]["max_ke_error"],
            "tilt": data["axis3_max_tilt_deg"],
        }],
    }
    panels = (
        {"id": "l", "y": "l_err", "label": "|Δ|L||", "unit": "", "tone": "accent"},
        {"id": "ke", "y": "ke_err", "label": "|ΔT|", "unit": ""},
        {"id": "tilt", "y": "tilt", "label": "最大傾き", "unit": "deg"},
    )
    return bento_records(cases, title="保存と傾きの残差", panels=panels, columns=3)
