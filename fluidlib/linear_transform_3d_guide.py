"""Still projections comparing the ten 3D linear-transform scenarios (no animation).

The comparisons follow the side-by-side pairs of the source video
(https://x.com/mathelirium/status/2136819445154603510): Yaw | Roll,
Pitch | Depth shear, Volume fixed | Uniform scale, X-Reflection | Y-Reflection,
Onto a plane | Onto a line.
"""

from __future__ import annotations

from typing import Any

from fluidlib.linear_transform_3d_sim import (
    GUIDE_PAIRS,
    SCENARIO_ORDER,
    SCENARIOS,
    SOURCE_URL,
    simulate_linear_transform_3d,
)
from fluidlib.timeline import card_board_records, compare_records, lesson_frames_records

LESSON_STEPS = {
    "3x3 行列": ("p' = M(t) p", "鳥の頂点群を時間とともに変形"),
    "行列式": ("det M は体積倍率と向き", "det = 1 なら体積一定"),
    "向きの反転": ("反射は a(t) が 0 を横切る", "det < 0 で裏返る"),
    "階数の低下": ("平面へ射影すると rank 3 -> 2", "直線へ射影すると rank 3 -> 1"),
}


def _data(result: dict[str, Any] | None) -> dict[str, Any]:
    return result if result is not None else simulate_linear_transform_3d()


def _round(value: float) -> float:
    return round(float(value), 12)


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="3x3 行列で 3D を変形する", guide=True)


def scenario_side(run: dict[str, Any]) -> dict[str, Any]:
    """One compare side: final determinant, rank and bounding-box extents."""
    final = run["samples"][-1]
    dx, dy, dz = final["bbox"]
    return {
        "label": run["label"],
        "metrics": {
            "det": _round(final["det"]),
            "rank": final["effective_rank"],
            "dx": _round(dx),
            "dy": _round(dy),
            "dz": _round(dz),
            "span": _round(final["span"]),
        },
        "verdict": final["orientation"],
    }


def pair_comparison(left: str, right: str, result: dict[str, Any] | None = None) -> list:
    """Side-by-side still comparison of two scenarios at their final frame."""
    data = _data(result)
    runs = data["scenarios"]
    if left not in runs or right not in runs:
        raise ValueError("both scenarios must be part of the result")
    return compare_records(
        title=f"{SCENARIOS[left]['label']} | {SCENARIOS[right]['label']}",
        left=scenario_side(runs[left]),
        right=scenario_side(runs[right]),
        caption=(
            f"{runs[left]['matrix_formula']} と {runs[right]['matrix_formula']} の最終フレーム。"
            "アニメーションは書かない。"
        ),
    )


def pair_comparisons(result: dict[str, Any] | None = None) -> list:
    """The five video pairs as still comparisons."""
    data = _data(result)
    records = []
    for left, right in GUIDE_PAIRS:
        records.extend(pair_comparison(left, right, data))
    return records


def summary_rows(result: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    """Plain summary table across all ten scenarios."""
    data = _data(result)
    rows = []
    for name in SCENARIO_ORDER:
        run = data["scenarios"][name]
        rows.append({
            "scenario": name,
            "label": run["label"],
            "matrix": run["matrix_formula"],
            "det_initial": _round(run["initial"]["det"]),
            "det_final": _round(run["final"]["det"]),
            "rank_initial": run["rank_initial"],
            "rank_final": run["rank_final"],
            "orientation_final": run["final"]["orientation"],
            "orientation_flipped": run["orientation_flipped"],
            "collapsed_seen": run["collapsed_seen"],
            "det_preserved": run["det_preserved"],
        })
    return rows


def summary_cards(result: dict[str, Any] | None = None) -> list:
    """One still card per scenario with determinant, rank and orientation."""
    cards = []
    for row in summary_rows(result):
        cards.append({
            "id": row["scenario"],
            "title": row["label"],
            "badge": str(row["rank_final"]),
            "lines": [
                row["matrix"],
                (f"det {row['det_initial']:g} -> {row['det_final']:g}, "
                 f"rank {row['rank_initial']} -> {row['rank_final']}"),
                {"text": row["orientation_final"], "tone": "tip"},
            ],
        })
    return card_board_records(
        title="3D 線形変換 10 種の最終状態",
        cards=cards,
        columns=2,
        numbered=True,
        caption="各シナリオの最終フレームを静止カードに並べた。アニメーションは書かない。",
        tags=("線形変換", "行列式", "静止投影"),
    )


def guide_summary(result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Machine-readable guide summary: rows, pairs and source."""
    data = _data(result)
    return {
        "schema": "linear-transform-3d-guide/v1",
        "source": SOURCE_URL,
        "rows": summary_rows(data),
        "pairs": [
            {"left": left, "right": right,
             "title": f"{SCENARIOS[left]['label']} | {SCENARIOS[right]['label']}"}
            for left, right in GUIDE_PAIRS
        ],
        "animation_played": False,
    }
