"""Still projections for the twenty hydrogen orbitals (no animation)."""

from __future__ import annotations

from .timeline import lesson_frames_records, state_frames_records

LESSON_STEPS = {
    "01 状態": ("図の実軌道は m >= 0 の 20 個", "n が大きさ、l と m が形。"),
    "02 動径節": ("節の数は n - l - 1", "(4,1,0) は 2、(4,3,3) は 0。"),
    "03 赤道": ("l - m が奇数なら赤道で消える", "偶数なら赤道に密度が残る。"),
    "04 静止": ("切断平面は動かさない", "各タイルの色は |psi|^2。"),
}


def hydrogen_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="水素軌道（静止）", guide=guide, tabs=tabs)


def hydrogen_state_frames(result: dict) -> list:
    return state_frames_records(
        {
            "赤道で消える": {
                "状態数": float(result["blank_count"]),
                "振幅": float(result["equatorial_blank_max"]),
            },
            "赤道に残る": {
                "状態数": float(result["kept_count"]),
                "振幅": float(result["equatorial_kept_min"]),
            },
        },
        title="赤道面の水素軌道",
    )
