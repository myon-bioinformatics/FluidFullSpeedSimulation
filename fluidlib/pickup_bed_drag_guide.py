"""Still projections for pickup-bed tailgate drag acceptance (no animation)."""

from __future__ import annotations

from fluidlib.pickup_bed_drag_sim import simulate_pickup_bed_drag
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

BED_STEPS = {
    "01 閉じた荷台": (
        "テールゲート上げ → 荷台内に遅い渦、屋根流れが滑る",
        "後流コアが細い",
    ),
    "02 開けた荷台": (
        "テールゲート下げ → 流れが荷台へ潜り、後流が太い",
        "運動量欠損が増える",
    ),
    "03 2D と実車": (
        "2D 制御体積は ΔCd を過大評価しがち（〜数十%）",
        "SSIS の有限幅補正 3D は参照帯 1–8%（実車測定ではない）",
    ),
    "04 離散受入": (
        "格子上の u(y) 欠損で符号だけを照合する",
        "CFD アニメや動画再生は置かない",
    ),
}


def bed_lesson_records() -> list:
    return lesson_frames_records(BED_STEPS, title="テールゲートと抗力", guide=True)


def bed_stages_board() -> list:
    cards = (
        {
            "id": "up",
            "title": "ゲート上げ",
            "badge": "渦",
            "lines": ["荷台内循環", "屋根流れが滑る", {"text": "細い後流", "tone": "tip"}],
        },
        {
            "id": "down",
            "title": "ゲート下げ",
            "badge": "潜り",
            "badge_tone": "warning",
            "lines": ["流れが荷台へ", "大きい後流", {"text": "抗力増", "tone": "tip"}],
        },
        {
            "id": "bands",
            "title": "帯",
            "badge": "SSIS",
            "lines": ["2D 25–45%", "3D 〜1–8%", {"text": "SSIS の参照帯", "tone": "tip"}],
        },
        {
            "id": "accept",
            "title": "受入",
            "badge": "FFSS",
            "lines": ["離散欠損積分", "ΔCd > 0", {"text": "時間発展なし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="荷台後流のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="テールゲートの効果を静止カードに並べた。",
        tags=("後流", "抗力"),
    )


def bed_numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_pickup_bed_drag()
    return state_frames_records(
        {
            "ゲート上げ": {
                "Cd": round(data["cd_up"], 6),
                "D": round(data["drag_up_n"], 6),
                "ΔCd/Cd": 0.0,
            },
            "ゲート下げ": {
                "Cd": round(data["cd_down"], 6),
                "D": round(data["drag_down_n"], 6),
                "ΔCd/Cd": round(data["relative_delta_cd"], 6),
            },
        },
        title="荷台抗力の離散標本",
        unit="",
        guide=True,
    )


def bed_compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_pickup_bed_drag()
    return compare_records(
        title="テールゲート上げ vs 下げ",
        caption="下げたほうが後流欠損が大きく、相対 ΔCd は正。",
        left={
            "label": "上げ（閉じた荷台）",
            "tone": "success",
            "verdict": "細い後流",
            "metrics": {
                "Cd": round(data["cd_up"], 4),
                "D": round(data["drag_up_n"], 4),
            },
        },
        right={
            "label": "下げ（開いた荷台）",
            "tone": "warning",
            "verdict": "太い後流",
            "metrics": {
                "Cd": round(data["cd_down"], 4),
                "D": round(data["drag_down_n"], 4),
            },
        },
    )
