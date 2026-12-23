"""Still projections for 6DOF rigid-body Translation | Rotation | Combined.

Hand-stepped pose frames; card-board construction; layout compare of the three
panels; optional residual bento. 3D airplane silhouette is a DRAgoWing
``spatial`` figure record (``dims=3``) — not a custom WebGL player.
Theme follows Pages ``theme: auto`` (no flip UI here).
"""

from __future__ import annotations

from fluidlib.rigid_body_6dof_sim import (
    MODES,
    panel_spatial_record,
    simulate_rigid_body_6dof,
    sixdof_spatial_record,
)
from fluidlib.timeline import (
    bento_records,
    card_board_layout_compare_records,
    card_board_records,
    lesson_frames_records,
    state_frames_records,
)

SIXDOF_STEPS = {
    "01 並進 3DOF": (
        "surge / sway / heave — 本体軸の直線矢印",
        "位置 3 数。向きは固定（R = I）。",
    ),
    "02 回転 3DOF": (
        "roll / pitch / yaw — 本体軸まわりの弧",
        "姿勢 3 角。位置は原点固定。",
    ),
    "03 合成 6DOF": (
        "Translation + Rotation = 6 独立パラメータ",
        "離散合成でも RᵀR ≈ I・det R ≈ 1 を受入。",
    ),
    "04 3D 静止図": (
        "飛行機シルエットの三パネル",
        "描画は DRAgoWing の spatial_figure（自作 3D エンジンは置かない）。",
    ),
}

PANEL_CARDS = (
    {
        "id": "translation",
        "title": "Translation",
        "badge": "3DOF",
        "lines": [
            "surge / sway / heave",
            "本体軸の両矢印",
            {"text": "R は単位行列のまま", "tone": "tip"},
        ],
    },
    {
        "id": "rotation",
        "title": "Rotation",
        "badge": "3DOF",
        "lines": [
            "roll / pitch / yaw",
            "本体軸まわりの弧",
            {"text": "位置は原点固定", "tone": "tip"},
        ],
    },
    {
        "id": "combined",
        "title": "Translation + Rotation",
        "badge": "6DOF",
        "badge_tone": "success",
        "lines": [
            "位置 3 + 姿勢 3",
            "同期した静止三パネル",
            {"text": "中割り・再生ループなし", "tone": "tip"},
        ],
    },
)


def sixdof_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        SIXDOF_STEPS,
        title="剛体 6DOF（並進 | 回転 | 合成）",
        guide=guide,
        tabs=tabs,
    )


def sixdof_stages_board() -> list:
    return card_board_records(
        title="6DOF 静止投影のつくりかた",
        cards=PANEL_CARDS,
        columns=3,
        numbered=True,
        caption=(
            "三パネルは独立描写。3D は DRAgoWing に渡す図形記録だけを持つ。"
            "theme: auto は Pages / guide.page.json 側。"
        ),
        tags=("剛体", "6DOF", "SE(3)"),
    )


def mode_layout_compare(res: dict | None = None) -> list:
    """Grid/list compare of Translation / Rotation / Combined panels."""
    pack = res if res is not None else simulate_rigid_body_6dof()
    return card_board_layout_compare_records(
        title="Translation | Rotation | Combined",
        cards=PANEL_CARDS,
        grid_columns=3,
        grid_label="格子",
        rows_label="縦並び",
        numbered=True,
        caption=(
            f"samples={pack['samples']} "
            f"ortho≤{_fmt(pack['max_orthonormal_residual'])}（空間図は別 TOON / DRAgoWing）"
        ),
        tags=("剛体", "6DOF"),
    )


def independent_spatial_panels(res: dict | None = None, *, step: int | None = None) -> list:
    """Three separate spatial stills for the same hand-stepped index."""
    pack = res if res is not None else simulate_rigid_body_6dof()
    k = pack["samples"] - 1 if step is None else step
    return [
        {
            "spatial": panel_spatial_record(
                pack["modes"]["translation"]["frames"][k],
                title="Translation（surge / sway）",
                show_translation=True,
                show_rotation=False,
            )
        },
        {
            "spatial": panel_spatial_record(
                pack["modes"]["rotation"]["frames"][k],
                title="Rotation（yaw 平面弧）",
                show_translation=False,
                show_rotation=True,
            )
        },
        {
            "spatial": panel_spatial_record(
                pack["modes"]["combined"]["frames"][k],
                title="Translation + Rotation",
                show_translation=True,
                show_rotation=True,
            )
        },
    ]


def pose_state_frames(res: dict | None = None) -> list:
    """Hand-stepped combined-mode poses as shared-metric state frames."""
    pack = res if res is not None else simulate_rigid_body_6dof()
    states = {}
    for frame in pack["modes"]["combined"]["frames"]:
        label = f"t={frame['t']:.2f}"
        p = frame["params"]
        states[label] = {
            "surge": round(p["surge"], 6),
            "sway": round(p["sway"], 6),
            "heave": round(p["heave"], 6),
            "roll": round(p["roll"], 6),
            "pitch": round(p["pitch"], 6),
            "yaw": round(p["yaw"], 6),
            "R_ortho": round(frame["orthonormal_residual"], 12),
        }
    return state_frames_records(
        states,
        title="6DOF 標本（手送り・合成モード）",
        guide=True,
    )


def mode_mask_state_frames(res: dict | None = None, *, step: int | None = None) -> list:
    """Same time index across the three modes (tabs-friendly stills)."""
    pack = res if res is not None else simulate_rigid_body_6dof()
    k = pack["samples"] - 1 if step is None else step
    states = {}
    for mode in MODES:
        frame = pack["modes"][mode]["frames"][k]
        p = frame["params"]
        states[mode] = {
            "surge": round(p["surge"], 6),
            "sway": round(p["sway"], 6),
            "heave": round(p["heave"], 6),
            "roll": round(p["roll"], 6),
            "pitch": round(p["pitch"], 6),
            "yaw": round(p["yaw"], 6),
            "active_dof": float(frame["active_dof"]),
        }
    return state_frames_records(
        states,
        title=f"同一時刻の三モード（step={k}）",
        tabs=True,
    )


def residual_bento(res: dict | None = None) -> list:
    """One-instant residual cards (bento) instead of a live metric strip."""
    pack = res if res is not None else simulate_rigid_body_6dof()
    cases = {
        "6DOF": [
            {
                "step": 0,
                "ortho": pack["max_orthonormal_residual"],
                "mask": pack["mode_mask_error"],
                "compose": pack["composition"]["max_orthonormal_residual"],
                "dof": float(pack["dof"]),
            }
        ],
    }
    panels = (
        {"id": "ortho", "y": "ortho", "label": "|RᵀR−I|, |det−1|", "unit": "", "tone": "accent"},
        {"id": "mask", "y": "mask", "label": "mode mask 誤差", "unit": ""},
        {"id": "compose", "y": "compose", "label": "合成残差", "unit": ""},
        {"id": "dof", "y": "dof", "label": "DOF", "unit": ""},
    )
    return bento_records(cases, title="6DOF 離散受入", panels=panels, columns=2)


def residual_summary(res: dict | None = None) -> dict:
    pack = res if res is not None else simulate_rigid_body_6dof()
    return {
        "max_orthonormal_residual": pack["max_orthonormal_residual"],
        "mode_mask_error": pack["mode_mask_error"],
        "composition_residual": pack["composition"]["max_orthonormal_residual"],
        "samples": pack["samples"],
        "dof": pack["dof"],
    }


def sixdof_figure_record(res: dict | None = None, *, step: int | None = None) -> dict:
    """DRAgoWing ``dragowing-figure`` record ``{kind, args}`` of the 3D three-panel still."""
    return {"kind": "spatial", "args": sixdof_spatial_record(res, step=step)}


def _fmt(value: float) -> str:
    return "<1e-12" if 0 <= value < 1e-12 else f"{value:.3e}"
