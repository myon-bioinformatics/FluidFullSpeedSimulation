"""Still projections for Lagrangian disk-in-bowl acceptance (no animation)."""

from __future__ import annotations

from fluidlib.lagrangian_disk_bowl_sim import simulate_lagrangian_disk_bowl
from fluidlib.timeline import (
    card_board_records,
    lesson_frames_records,
    state_frames_records,
)

DISK_STEPS = {
    "01 ラグランジアン": (
        "L = T − V（ばねの縦揺れ x とリム角 φ）",
        "閉形式の T,V,EL は SSIS lagrangian_disk_bowl_reference",
    ),
    "02 オイラー・ラグランジュ": (
        "d/dt(∂L/∂q̇) = ∂L/∂q が連成2式を与える",
        "離散は RK4 で積分する",
    ),
    "03 エネルギー": (
        "E = T + V が軌道上でほぼ一定",
        "作用の停留は Aoi の数学命題",
    ),
    "04 小振動": (
        "線形の解析参照: ω_x = √(k/M)、ω_φ = √(g/R)",
        "微小振幅の参照であり、非線形軌道からの周波数計測ではない",
    ),
}


def disk_lesson_records() -> list:
    return lesson_frames_records(DISK_STEPS, title="ばね鉢と円盤", guide=True)


def disk_stages_board() -> list:
    cards = (
        {
            "id": "L",
            "title": "L",
            "badge": "T−V",
            "lines": ["ばね + 重力", "リム運動学", {"text": "SSIS 閉形式", "tone": "tip"}],
        },
        {
            "id": "el",
            "title": "EL",
            "badge": "2DOF",
            "lines": ["x と φ が連成", "質量行列を解く", {"text": "RK4 離散", "tone": "tip"}],
        },
        {
            "id": "E",
            "title": "エネルギー",
            "badge": "保存",
            "badge_tone": "success",
            "lines": ["T+V ≈ 一定", "作用は Aoi", {"text": "停留検査は数学側", "tone": "tip"}],
        },
        {
            "id": "mode",
            "title": "小振動",
            "badge": "ω",
            "lines": ["縦: √(k/M)", "角: √(g/R)", {"text": "製造解と照合", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="ラグランジュ円盤のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="動画の作用原理デモを静止カードに写した。",
        tags=("解析力学", "EL"),
    )


def disk_numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_lagrangian_disk_bowl(sample_count=3)
    return state_frames_records(
        {
            "開始": {
                "E": round(data["energy_0_j"], 6),
                "max|ΔE|": 0.0,
                "|Δx|": 0.0,
                "|Δφ|": 0.0,
            },
            "終了": {
                "E": round(data["energy_final_j"], 6),
                "max|ΔE|": float(f"{data['max_energy_error_j']:.6e}"),
                "|Δx|": round(data["modal_x_error"], 6),
                "|Δφ|": round(data["modal_phi_error"], 6),
            },
        },
        title="円盤ラグランジュの離散標本",
        unit="",
        guide=True,
    )
