"""Still-projection records for Bernoulli body comparison (no animation)."""

from __future__ import annotations

from fluidlib.bernoulli_bodies_sim import BODIES, body_spatial_record, simulate_bernoulli_bodies
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    state_frames_records,
)


BERNOULLI_STEPS = (
    ("streamline", "流線", "同じ流線上で H が一定"),
    ("speed", "速さ", "狭い所ほど速い（連続の式）"),
    ("pressure", "圧力", "速い所は静圧が低い（Bernoulli）"),
    ("cylinder", "円柱", "表面 Cp = 1 − 4 sin²θ（ポテンシャル）"),
    ("dalembert", "抗力0", "非粘性では閉曲線の Cd = 0"),
    ("circulation", "循環", "Γ があると揚力 ρUΓ（KJ）"),
)


def bernoulli_stages_board():
    cards = [
        {
            "id": key,
            "title": title,
            "badge": str(i + 1),
            "lines": [blurb, {"text": "数式の判定は Aoi、物理参照は SSIS", "tone": "tip"}],
        }
        for i, (key, title, blurb) in enumerate(BERNOULLI_STEPS)
    ]
    return card_board_records(
        title="Bernoulli と物体まわりの流れ",
        cards=cards,
        columns=3,
        numbered=True,
        caption="動画の段階を静止カードに並べた。流線の中割りや再生ループは書かない。",
        tags=("Bernoulli", "potential-flow"),
    )


def body_compare_records(res: dict | None = None):
    """Side-by-side still metrics: circle vs airfoil (capsule noted in caption)."""
    data = res or simulate_bernoulli_bodies()
    circle = data["channels"]["circle"]
    airfoil = data["channels"]["airfoil"]
    return compare_records(
        title="円柱 vs 翼型（バイパス保存）",
        left={
            "label": "circle",
            "metrics": {
                "下流パケット": circle["final_downstream"],
                "保存": int(circle["conserved"]),
            },
            "verdict": "ポテンシャル Cd=0",
        },
        right={
            "label": "airfoil",
            "metrics": {
                "下流パケット": airfoil["final_downstream"],
                "保存": int(airfoil["conserved"]),
            },
            "verdict": "揚力は循環側（SSIS）",
        },
        caption=(
            f"capsule も含め {', '.join(BODIES)} のバイパスは同じトポロジ。"
            "伴流抗力の物理は SSIS の非粘性参照の外。"
        ),
    )


def numeric_frames(res: dict | None = None):
    data = res or simulate_bernoulli_bodies()
    # Shared metric keys across panels (state_frames contract).
    states = {
        "よどみ点 θ=0": {
            "Cp": round(data["stagnation_cp"], 6),
            "Cd": 0.0,
            "Cl": 0.0,
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "赤道 θ=π/2": {
            "Cp": round(data["equator_cp"], 6),
            "Cd": 0.0,
            "Cl": 0.0,
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "力係数": {
            "Cp": round(data["stagnation_cp"], 6),
            "Cd": round(data["drag_coefficient"], 6),
            "Cl": round(data["lift_coefficient"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
        "Bernoulli": {
            "Cp": round(data["equator_cp"], 6),
            "Cd": round(data["drag_coefficient"], 6),
            "Cl": round(data["lift_coefficient"], 6),
            "ΔH": round(data["head_residual_pa"], 6),
        },
    }
    return state_frames_records(
        states,
        title="円柱ポテンシャルの受入",
        unit="",
        guide=True,
    )


def body_spatial_panels():
    return [body_spatial_record(kind) for kind in BODIES]
