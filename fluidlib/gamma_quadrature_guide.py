"""Still projections for Gamma quadrature acceptance (no animation).

Maps the still table onto existing rich-Markdown records. Theme follows
Pages ``theme: auto``. No 3D |Γ| surface and no animation engine.
"""

from __future__ import annotations

from .gamma_quadrature_sim import simulate_gamma_quadrature
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 積分": (
        "Γ(z) = ∫_0^∞ t^(z−1) e^(−t) dt （z>0）",
        "数学の定義は Aoi。ここは離散求積だけ。",
    ),
    "02 求積": (
        "t = u² のあと複合 Simpson",
        "文書化した分割数で math.gamma と比べる。",
    ),
    "03 半整数": (
        "Γ(1/2) ≈ √π",
        "求積値と math.gamma(0.5) を同じ表に残す。",
    ),
    "04 階乗": (
        "Γ(n+1) = n!",
        "n=1..5 を記録する。",
    ),
}


def gamma_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel)."""
    return lesson_frames_records(
        LESSON_STEPS, title="ガンマ関数の離散求積（静止）", guide=guide, tabs=tabs)


def gamma_stages_board() -> list:
    """Numbered construction poster for the still claims."""
    cards = (
        {
            "id": "def",
            "title": "積分",
            "badge": "Γ",
            "lines": ["t^(z−1) e^(−t)", "z>0", {"text": "定義は Aoi", "tone": "tip"}],
        },
        {
            "id": "quad",
            "title": "求積",
            "badge": "Simpson",
            "lines": ["t=u²", "math.gamma と比較", {"text": "SSIS なし", "tone": "tip"}],
        },
        {
            "id": "half",
            "title": "Γ(1/2)",
            "badge": "√π",
            "lines": ["半整数", "静止表", {"text": "3D なし", "tone": "tip"}],
        },
        {
            "id": "fact",
            "title": "階乗",
            "badge": "n!",
            "lines": ["Γ(n+1)=n!", "n=1..5", {"text": "恒等式の記録", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="ガンマ求積の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        legend=(
            {"key": "quad", "label": "求積", "tone": "info", "mark": "∫"},
            {"key": "id", "label": "恒等", "tone": "success", "mark": "="},
        ),
        caption="四枚を静止カードに並べた。|Γ| の 3D も GIF も書かない。theme: auto は Pages 側。",
        tags=("ガンマ", "求積", "静止投影"),
    )


def quad_vs_gamma_compare(res: dict | None = None) -> list:
    """Quadrature vs math.gamma at one documented z."""
    data = res if res is not None else simulate_gamma_quadrature()
    row = next(item for item in data["rows"] if item["z"] == 0.5)
    return compare_records(
        title="求積と math.gamma",
        caption="z=1/2。複合 Simpson の求積と標準ライブラリの math.gamma を比べる。",
        left={
            "label": "離散求積",
            "tone": "info",
            "verdict": "∫ の格子和",
            "metrics": {"value": row["quadrature"], "z": row["z"]},
        },
        right={
            "label": "math.gamma",
            "tone": "success",
            "verdict": "照合",
            "metrics": {"value": row["math_gamma"], "誤差": row["abs_error"]},
        },
    )


def gamma_table_frames(res: dict | None = None) -> list:
    """Still table rows as state frames."""
    data = res if res is not None else simulate_gamma_quadrature()
    half = data["rows"][0]
    fact = data["factorial_rows"][0]
    real = data["rows"][-1]
    return state_frames_records(
        {
            "z=1/2": {
                "求積": half["quadrature"],
                "math.gamma": half["math_gamma"],
                "√π": data["sqrt_pi"],
            },
            "Γ(2)=1!": {
                "求積": fact["quadrature"],
                "math.gamma": fact["gamma_n_plus_1"],
                "√π": data["sqrt_pi"],
            },
            "z=3.7": {
                "求積": real["quadrature"],
                "math.gamma": real["math_gamma"],
                "√π": data["sqrt_pi"],
            },
        },
        title="ガンマ求積の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def residual_bento(res: dict | None = None) -> list:
    """One-instant residual cards for quadrature and the two identities."""
    data = res if res is not None else simulate_gamma_quadrature()
    cases = {
        "求積": [{
            "step": 0,
            "quad_err": data["max_quad_error"],
            "half_err": data["half_error"],
            "fact_err": data["max_factorial_error"],
        }],
    }
    panels = (
        {"id": "quad", "y": "quad_err", "label": "最大 |求積−Γ|", "unit": "", "tone": "accent"},
        {"id": "half", "y": "half_err", "label": "|Γ(1/2)−√π|", "unit": ""},
        {"id": "fact", "y": "fact_err", "label": "最大 |Γ(n+1)−n!|", "unit": ""},
    )
    return bento_records(cases, title="ガンマ受入の残差", panels=panels, columns=3)
