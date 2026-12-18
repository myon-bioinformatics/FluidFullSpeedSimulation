"""Still-projection records for Bernoulli gripper (no animation)."""

from __future__ import annotations

from fluidlib.bernoulli_gripper_sim import pad_spatial_record, simulate_bernoulli_gripper
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    state_frames_records,
)


GRIPPER_STEPS = (
    ("jet", "噴流", "ノズルから隙間へ空気を押し出す"),
    ("radial", "放射流", "v_r = Q/(2π r h)（連続の式）"),
    ("suction", "負圧", "速い所は静圧が低い（Bernoulli）"),
    ("lift", "吸着力", "F = (ρ Q²/(4π h²)) ln(R/r₀)"),
    ("exhaust", "排出", "外縁から周囲へ排気（質量保存）"),
)


def gripper_stages_board():
    cards = [
        {
            "id": key,
            "title": title,
            "badge": str(i + 1),
            "lines": [blurb, {"text": "数式の判定は Aoi、物理参照は SSIS", "tone": "tip"}],
        }
        for i, (key, title, blurb) in enumerate(GRIPPER_STEPS)
    ]
    return card_board_records(
        title="Bernoulli グリッパ（非接触）",
        cards=cards,
        columns=3,
        numbered=True,
        caption=(
            "グリッパ解説動画のうち流体だけの段階を静止カードに並べた。"
            "平行・磁気・針などの機械チャックは書かない。再生ループも書かない。"
        ),
        tags=("Bernoulli", "gripper"),
    )


def lift_compare_records(res: dict | None = None):
    data = res or simulate_bernoulli_gripper()
    narrow = simulate_bernoulli_gripper(gap_m=data["gap_m"] / 2.0)
    return compare_records(
        title="隙間を半分にすると吸着力",
        left={
            "label": f"h={data['gap_m']:.3g} m",
            "metrics": {
                "揚力 N": round(data["lift_n"], 6),
                "内縁 Δp": round(data["inner_pressure_drop_pa"], 3),
            },
            "verdict": "基準隙間",
        },
        right={
            "label": f"h={narrow['gap_m']:.3g} m",
            "metrics": {
                "揚力 N": round(narrow["lift_n"], 6),
                "内縁 Δp": round(narrow["inner_pressure_drop_pa"], 3),
            },
            "verdict": "F ∝ 1/h²",
        },
        caption="機械チャックのカタログ対比はしない。隙間高さだけを変えた流体モデル。",
    )


def numeric_frames(res: dict | None = None):
    data = res or simulate_bernoulli_gripper()
    states = {
        "内縁速度": {
            "v_r": round(data["inner_speed_mps"], 6),
            "Δp": round(data["inner_pressure_drop_pa"], 3),
            "F": round(data["lift_n"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "吸着力": {
            "v_r": round(data["inner_speed_mps"], 6),
            "Δp": round(data["inner_pressure_drop_pa"], 3),
            "F": round(data["lift_n"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "放射流頭": {
            "v_r": round(data["inner_speed_mps"], 6),
            "Δp": round(data["inner_pressure_drop_pa"], 3),
            "F": round(data["lift_n"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "パケット保存": {
            "v_r": round(data["inner_speed_mps"], 6),
            "Δp": round(data["inner_pressure_drop_pa"], 3),
            "F": round(data["lift_n"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
    }
    return state_frames_records(
        states,
        title="Bernoulli グリッパの受入",
        unit="",
        guide=True,
    )


def pad_spatial_panels():
    return [pad_spatial_record()]
