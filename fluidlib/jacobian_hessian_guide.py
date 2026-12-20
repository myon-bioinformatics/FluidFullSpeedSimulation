"""Still projections for Jacobian / Hessian / Newton (no animation).

Maps gradient, Jacobian of the gradient, Hessian, and Newton onto existing
rich-Markdown records. Theme follows Pages ``theme: auto``. Drawing stays
with DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from .jacobian_hessian_sim import simulate_jacobian_hessian
from .timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 鉢": (
        "f(x,y)=x⁴/24 + x² − 2xy + (5/2)y²",
        "一本の関数が勾配・ヤコビアン・ヘッセを載せる。",
    ),
    "02 勾配": (
        "∇f は等高線に直交して上る向き",
        "有限差分と解析勾配を文書化した点で比べる。",
    ),
    "03 ヤコビアン": (
        "J_F は微小円を楕円へ写す一次近似",
        "勾配のヤコビアン J_∇f を同じ格子で取る。",
    ),
    "04 ヘッセ": (
        "H_f = J_∇f（f が C²）",
        "印刷された一組の行列は静止観測として残す。",
    ),
    "05 Newton": (
        "x ← x − H⁻¹ ∇f",
        "動画は座標を出さない。模型の始点だけを使う。",
    ),
}


def jacobian_hessian_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        LESSON_STEPS, title="ヤコビアンとヘッセと Newton", guide=guide, tabs=tabs)


def jacobian_hessian_stages_board() -> list:
    """Numbered construction poster for the still claims."""
    cards = (
        {
            "id": "bowl",
            "title": "鉢",
            "badge": "f",
            "lines": [
                "x⁴/24 + x² − 2xy + (5/2)y²",
                "最小は原点",
                {"text": "数学命題は Aoi", "tone": "tip"},
            ],
        },
        {
            "id": "grad",
            "title": "勾配",
            "badge": "∇f",
            "lines": [
                "等高線に直交",
                "有限差分と解析",
                {"text": "文書化した点", "tone": "tip"},
            ],
        },
        {
            "id": "jac",
            "title": "ヤコビアン",
            "badge": "J",
            "lines": [
                "円を楕円へ",
                "J_∇f",
                {"text": "det J と A'/A は別量", "tone": "tip"},
            ],
        },
        {
            "id": "hess",
            "title": "ヘッセ",
            "badge": "H",
            "badge_tone": "success",
            "lines": [
                "H_f = J_∇f",
                "印刷行列の一組",
                {"text": "鞍点の固有値", "tone": "tip"},
            ],
        },
        {
            "id": "newton",
            "title": "Newton",
            "badge": "3歩",
            "lines": [
                "模型の始点",
                "動画座標は未印刷",
                {"text": "勾配降下と比較", "tone": "tip"},
            ],
        },
    )
    return card_board_records(
        title="ヤコビアン・ヘッセ・Newton の静止段階",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "grad", "label": "勾配", "tone": "info", "mark": "∇"},
            {"key": "hess", "label": "ヘッセ", "tone": "success", "mark": "H"},
            {"key": "newton", "label": "Newton", "tone": "warning", "mark": "N"},
        ),
        groups=(
            {"label": "微分", "ids": ("bowl", "grad", "jac")},
            {"label": "二次と反復", "ids": ("hess", "newton")},
        ),
        caption="段階を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。",
        tags=("ヤコビアン", "ヘッセ", "Newton"),
    )


def newton_vs_descent_compare(res: dict | None = None) -> list:
    """Newton after three model steps vs gradient descent (no swipe morph)."""
    data = res if res is not None else simulate_jacobian_hessian()
    newton = data["newton_path"][min(3, data["newton_steps"])]
    descent = data["gd_path"][min(3, data["gd_steps"])]
    return compare_records(
        title="Newton 3 歩と勾配降下 3 歩",
        caption=(
            "始点は模型であり、動画の測定ではない。"
            "同じ模型始点から 3 歩進めたときの |∇f| を並べる。"
        ),
        left={
            "label": "Newton 3 歩",
            "tone": "info",
            "verdict": "底に近い",
            "metrics": {
                "x": round(newton["x"], 12),
                "y": round(newton["y"], 12),
                "f": round(newton["f"], 12),
                "|∇f|": round(newton["grad_norm"], 12),
            },
        },
        right={
            "label": "勾配降下 3 歩",
            "tone": "warning",
            "verdict": "まだ途中",
            "metrics": {
                "x": round(descent["x"], 12),
                "y": round(descent["y"], 12),
                "f": round(descent["f"], 12),
                "|∇f|": round(descent["grad_norm"], 12),
            },
        },
    )


def newton_frames(res: dict | None = None) -> list:
    """Newton iterates as still state frames."""
    data = res if res is not None else simulate_jacobian_hessian()
    path = data["newton_path"]
    last = min(3, data["newton_steps"])
    states = {}
    labels = ("模型始点", "Newton 1 歩", "Newton 2 歩", "Newton 3 歩")
    for index, label in enumerate(labels[: last + 1]):
        row = path[index]
        states[label] = {
            "x": round(row["x"], 12),
            "y": round(row["y"], 12),
            "f": round(row["f"], 12),
            "|∇f|": round(row["grad_norm"], 12),
        }
    if len(states) < 2:
        raise ValueError("Newton frames need at least two iterates")
    return state_frames_records(
        states, title="Newton 反復（模型の始点）", unit="", guide=True, body="checklist")


def printed_pair_frames() -> list:
    """One printed Jacobian-vs-Hessian matrix pair as still observations."""
    h = simulate_jacobian_hessian()
    shared_h = {
        "H11": h["printed_h_at_p"][0][0],
        "H12": h["printed_h_at_p"][0][1],
        "H21": h["printed_h_at_p"][1][0],
        "H22": h["printed_h_at_p"][1][1],
        "λ1": h["printed_saddle_lambda1"],
        "λ2": h["printed_saddle_lambda2"],
    }
    shared_j = {
        "H11": h["printed_j_grad_at_p"][0][0],
        "H12": h["printed_j_grad_at_p"][0][1],
        "H21": h["printed_j_grad_at_p"][1][0],
        "H22": h["printed_j_grad_at_p"][1][1],
        "λ1": h["printed_saddle_lambda1"],
        "λ2": h["printed_saddle_lambda2"],
    }
    return state_frames_records(
        {
            "印刷 H_f(p)": shared_h,
            "印刷 J_∇f(p)": shared_j,
        },
        title="印刷された H_f(p) と J_∇f(p)",
        unit="",
        guide=True,
        body="checklist",
    )


def printed_area_compare() -> list:
    """Printed det J and finite A'/A stay distinct observations."""
    data = simulate_jacobian_hessian()
    return compare_records(
        title="印刷 det J と有限の A'/A",
        caption=(
            "動画は det J = 0.40 と A'/A = 0.45 を並べる。"
            "近い値だが、同じ量としては定義しない。"
        ),
        left={
            "label": "印刷 det J",
            "tone": "info",
            "verdict": "ヤコビアンの行列式",
            "metrics": {"値": data["printed_det_j"]},
        },
        right={
            "label": "印刷 A'/A",
            "tone": "warning",
            "verdict": "有限面積比",
            "metrics": {"値": data["printed_area_ratio"]},
        },
    )
