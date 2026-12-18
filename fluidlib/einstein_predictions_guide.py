"""Still-projection records for Einstein predictions (no animation)."""

from __future__ import annotations

from fluidlib.einstein_predictions_sim import simulate_einstein_predictions
from fluidlib.timeline import card_board_records, compare_records, state_frames_records

EINSTEIN_STEPS = (
    ("lensing", "重力レンズ", "質量が光を曲げる（確認済）"),
    ("waves", "重力波", "連星が Chirp で放射（確認済）"),
    ("dilation", "時間遅れ", "dτ = dt √(1−v²/c²)"),
    ("shadow", "ブラックホール影", "影 ≈ 2.6 × 地平線"),
    ("white", "ホワイトホール", "解としては妥当・未観測"),
    ("worm", "ワームホール", "解としては妥当・未観測"),
)


def einstein_stages_board():
    cards = [
        {
            "id": key,
            "title": title,
            "badge": str(i + 1),
            "lines": [blurb, {"text": "数式は Aoi、閉形式は SSIS", "tone": "tip"}],
        }
        for i, (key, title, blurb) in enumerate(EINSTEIN_STEPS)
    ]
    return card_board_records(
        title="Einstein の予測（6 枚）",
        cards=cards,
        columns=3,
        numbered=True,
        caption="動画の 2×3 を静止カードに並べた。時空の中割りや再生ループは書かない。",
        tags=("Einstein", "GR"),
    )


def confirmed_compare(res: dict | None = None):
    data = res or simulate_einstein_predictions()
    return compare_records(
        title="確認済 vs 未確認",
        left={
            "label": "confirmed",
            "metrics": {"件数": float(data["confirmed_count"])},
            "verdict": "4 件が観測と整合",
        },
        right={
            "label": "unconfirmed",
            "metrics": {"件数": float(data["unconfirmed_count"])},
            "verdict": "白ホール・ワームホール",
        },
        caption="観測の有無はカタログ。数値ソルバは持たない。",
    )


def numeric_frames(res: dict | None = None):
    data = res or simulate_einstein_predictions()
    # Shared metric keys; at most 8 panels.
    states = {
        f"β={row['beta']:.1f}": {
            "factor": round(row["lorentz_factor"], 6),
            "tau_s": round(row["proper_time_s"], 6),
            "error": float(row["factor_error"]),
        }
        for row in data["dilation_rows"][:4]
    }
    states["影/地平線"] = {
        "factor": round(data["shadow_over_horizon"], 6),
        "tau_s": 0.0,
        "error": float(data["shadow_ratio_error"]),
    }
    return state_frames_records(
        states,
        title="時間遅れと影比",
        unit="",
        guide=True,
    )


def catalog_frames(res: dict | None = None):
    data = res or simulate_einstein_predictions()
    # Six predictions as numeric confirmed flags (same metric keys).
    states = {
        row["id"]: {
            "confirmed_flag": 1.0 if row["status"] == "confirmed" else 0.0,
            "shadow_ratio": round(data["shadow_over_horizon"], 6),
        }
        for row in data["catalog"]
    }
    return state_frames_records(
        states,
        title="予測カタログ",
        unit="",
        guide=True,
    )
