"""Still projections for the Jacobian area-folding loop (no animation)."""

from __future__ import annotations

from fluidlib.jacobian_fold_sim import simulate_closed_loop, simulate_grid_deformation
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

# Kept in this module so the shared fluidlib/guide_tables.toon stays untouched.
LESSON_STEPS = {
    "正方格子": ("f(x, y) = (x² + y, x y)", "J = [[2x, 1], [y, x]]"),
    "面積倍率": ("det J = 2x² − y", "面積は |det J| 倍"),
    "折り畳み": ("y = 2x² で det J = 0", "像は (3x², 2x³)、4u³ = 27v²"),
    "向きの反転": ("det J < 0 で裏返る", "閉ループで二度折り目を横切る"),
}


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="ヤコビアンは正方形を潰せる", guide=True)


def keypoint_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_closed_loop()
    states = {}
    for row in data["keypoints"]:
        states[row["label"]] = {
            "det J": round(row["det_j"], 12),
            "面積倍率": round(row["area_scale"], 12),
            "u": round(row["u"], 12),
            "v": round(row["v"], 12),
        }
    return state_frames_records(states, title="閉ループの要所", unit="", guide=True)


def orientation_compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_closed_loop()
    keys = {row["label"]: row for row in data["keypoints"]}
    start, flipped = keys["start"], keys["flipped"]
    return compare_records(
        title="向きの保存と反転",
        left={
            "label": "(1, 1)",
            "metrics": {"det J": start["det_j"], "面積倍率": start["area_scale"]},
            "verdict": start["orientation"],
        },
        right={
            "label": "(0.5, 3)",
            "metrics": {"det J": flipped["det_j"], "面積倍率": flipped["area_scale"]},
            "verdict": flipped["orientation"],
        },
        caption="折り目 y = 2x² を越えると det J の符号が変わり、向きが反転する。",
    )


def grid_cards(result: dict | None = None) -> list:
    data = result if result is not None else simulate_grid_deformation()
    anchors = data["anchors"]
    counts = data["cell_counts"]

    def corner(name: str) -> str:
        (x, y), (u, v) = anchors[name]["domain"], anchors[name]["image"]
        return f"({x:g}, {y:g}) → ({u:g}, {v:g})"

    cards = (
        {"id": "corners", "title": "四隅", "badge": "□",
         "lines": [corner("lower_left") + "、" + corner("lower_right"),
                  corner("upper_left") + "、" + corner("upper_right"),
                  {"text": "四隅の対応", "tone": "tip"}]},
        {"id": "horizontal", "title": "横線", "badge": "y",
         "lines": ["y 一定の線", "像は放物線", {"text": "受け入れ" if data["all_horizontal_parabolas"] else "不一致", "tone": "tip"}]},
        {"id": "vertical", "title": "縦線", "badge": "x",
         "lines": ["x 一定の線", "像は直線", {"text": "受け入れ" if data["all_vertical_lines"] else "不一致", "tone": "tip"}]},
        {"id": "mesh", "title": "格子の向き", "badge": "Σ",
         "lines": [f"保存 {counts['preserved']}", f"特異 {counts['singular']}", f"反転 {counts['flipped']}"]},
    )
    return card_board_records(
        title="[1, 2] × [1, 2] の格子変形",
        cards=cards,
        columns=2,
        numbered=True,
        caption="格子の変形を静止カードに並べた。アニメーションは書かない。",
        tags=("ヤコビアン", "折り畳み", "静止投影"),
    )
