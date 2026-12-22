"""Still projections for the radiation-shield figure (no animation)."""

from __future__ import annotations

from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = {
    "01 アルファ": ("紙で止まる", "娘核は質量数 -4、原子番号 -2。"),
    "02 ベータ": ("数 mm のアルミニウム", "図の説明であり、飛程の新しい式は置かない。"),
    "03 ガンマ": ("I = I0 exp(-mu x)", "鉛 5 cm の閉形式は 3.125%。表示は 3.3%。"),
    "04 中性子": ("水素で平均エネルギーが半分", "原子炉の模型は置かない。"),
}


def radiation_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="放射線の遮蔽（静止）", guide=guide, tabs=tabs)


def radiation_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "鉛 0 cm": {"透過": float(result["lead_layers"][0]["transmission"])},
            "鉛 5 cm": {"透過": float(result["five_layer_transmission"])},
        },
        title="鉛の半価層",
    )
