"""Still projections for Rutherford scattering acceptance (no animation)."""

from __future__ import annotations

from fluidlib.rutherford_scattering_sim import simulate_rutherford_scatter
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

STEPS = {
    "01 衝突径数": (
        "b を対数格子で標本",
        "tan(θ/2)=κ/(2 b KE) は SSIS",
    ),
    "02 Rutherford 則": (
        "N(θ) ∝ 1/sin⁴(θ/2)",
        "前方散乱が優勢であることを受け入れる",
    ),
    "03 結論": (
        "ほとんどが直進、ごく一部が大角",
        "空疎な原子＋微小な核",
    ),
    "04 役割分担": (
        "数学 → Aoi / 閉形式 → SSIS / 離散受入 → FFSS",
        "粒子動画の再生は置かない",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="Rutherford 散乱", guide=True)


def stages_board() -> list:
    cards = (
        {
            "id": "beam",
            "title": "α ビーム",
            "badge": "入射",
            "lines": ["衝突径数 b", "運動エネルギー KE", {"text": "閉形式は SSIS", "tone": "tip"}],
        },
        {
            "id": "foil",
            "title": "金箔",
            "badge": "核",
            "lines": ["クーロン散乱", "大半は直進", {"text": "空疎な空間", "tone": "tip"}],
        },
        {
            "id": "law",
            "title": "1/sin⁴",
            "badge": "N(θ)",
            "badge_tone": "success",
            "lines": ["前方優勢", "大角は稀", {"text": "ヒストグラムなしの比", "tone": "tip"}],
        },
        {
            "id": "accept",
            "title": "受入",
            "badge": "FFSS",
            "lines": ["forward_ratio > 1", "mostly_forward", {"text": "時間発展なし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="金箔実験のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="Rutherford 散乱の段階を静止カードに並べた。",
        tags=("原子核", "散乱"),
    )


def numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_rutherford_scatter()
    return state_frames_records(
        {
            "前方": {
                "直進数": float(data["straight_count"]),
                "後方数": float(data["bounced_count"]),
                "前方比": round(data["forward_ratio"], 4),
            },
            "判定": {
                "直進数": float(data["straight_count"]),
                "後方数": float(data["bounced_count"]),
                "前方比": round(data["forward_ratio"], 4),
            },
        },
        title="Rutherford 離散標本",
        unit="",
        guide=True,
    )


def compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_rutherford_scatter()
    return compare_records(
        title="前方 vs 大角",
        left={
            "label": "前方優勢",
            "metrics": {"前方比": round(data["forward_ratio"], 4)},
            "verdict": "accept" if data["forward_dominant"] else "reject",
        },
        right={
            "label": "直進>後方",
            "metrics": {
                "直進": float(data["straight_count"]),
                "後方": float(data["bounced_count"]),
            },
            "verdict": "accept" if data["mostly_forward"] else "reject",
        },
        caption="閉形式の前方優勢と離散格子の直進優勢を並べる。",
    )
