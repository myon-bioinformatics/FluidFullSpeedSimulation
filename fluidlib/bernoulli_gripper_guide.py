"""Still-projection records for Bernoulli gripper (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.bernoulli_gripper_sim import pad_spatial_record, simulate_bernoulli_gripper
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    state_frames_records,
)


GRIPPER_STEPS = guide_tables()["steps"]["bernoulli_gripper"]["GRIPPER_STEPS"]  # 📜 fluidlib/guide_tables.toon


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
                "内縁 Δp Pa": round(data["inner_pressure_drop_pa"], 3),
            },
            "verdict": "基準隙間",
        },
        right={
            "label": f"h={narrow['gap_m']:.3g} m",
            "metrics": {
                "揚力 N": round(narrow["lift_n"], 6),
                "内縁 Δp Pa": round(narrow["inner_pressure_drop_pa"], 3),
            },
            "verdict": "F ∝ 1/h²",
        },
        caption="機械チャックのカタログ対比はしない。隙間高さだけを変えた流体モデル。",
    )


def numeric_frames(res: dict | None = None):
    data = res or simulate_bernoulli_gripper()
    states = {
        "内縁速度": {
            "v_r / m·s⁻¹": round(data["inner_speed_mps"], 6),
            "Δp / Pa": round(data["inner_pressure_drop_pa"], 3),
            "F / N": round(data["lift_n"], 6),
            "ΔH / Pa": round(data["head_residual_pa"], 6),
        },
        "吸着力": {
            "v_r / m·s⁻¹": round(data["inner_speed_mps"], 6),
            "Δp / Pa": round(data["inner_pressure_drop_pa"], 3),
            "F / N": round(data["lift_n"], 6),
            "ΔH / Pa": round(data["head_residual_pa"], 6),
        },
        "放射流頭": {
            "v_r / m·s⁻¹": round(data["inner_speed_mps"], 6),
            "Δp / Pa": round(data["inner_pressure_drop_pa"], 3),
            "F / N": round(data["lift_n"], 6),
            "ΔH / Pa": round(data["head_residual_pa"], 6),
        },
        "パケット保存": {
            "v_r / m·s⁻¹": round(data["inner_speed_mps"], 6),
            "Δp / Pa": round(data["inner_pressure_drop_pa"], 3),
            "F / N": round(data["lift_n"], 6),
            "ΔH / Pa": round(data["head_residual_pa"], 6),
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
