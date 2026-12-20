"""Still projections for rigid-rotor linear drag (no animation)."""

from __future__ import annotations

from .rotational_drag_sim import simulate_zero_and_positive_drag
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 方程式": (
        "I dω/dt = -b ω",
        "線形の回転抵抗。駆動振動子・スピン歳差・回転直線機構とは別。",
    ),
    "02 真空": (
        "b = 0 なら ω とエネルギーは一定",
        "述べた許容内で受け入れる。",
    ),
    "03 正の抵抗": (
        "b > 0 ならエネルギーは減る",
        "離散エネルギーは E0 exp(-2 (b/I) t) に近い。",
    ),
    "04 非主張": (
        "強い風は真空極限ではない",
        "黄金螺旋は減衰を止めない。",
    ),
}


def drag_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="回転抵抗（静止）", guide=guide, tabs=tabs)


def drag_stages_board() -> list:
    cards = (
        {
            "id": "ode",
            "title": "方程式",
            "badge": "ω",
            "lines": ["I dω/dt = -b ω", "RK4 離散", {"text": "閉形式は SSIS", "tone": "tip"}],
        },
        {
            "id": "vacuum",
            "title": "b = 0",
            "badge": "0",
            "lines": ["ω 一定", "E 一定", {"text": "真空", "tone": "tip"}],
        },
        {
            "id": "decay",
            "title": "b > 0",
            "badge": "↓",
            "lines": ["エネルギー減少", "閉形式に近い", {"text": "正の抵抗", "tone": "tip"}],
        },
        {
            "id": "claims",
            "title": "非主張",
            "badge": "≠",
            "lines": ["強風は真空ではない", "螺旋は止めない", {"text": "静止", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="回転抵抗の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        caption="真空と正の抵抗を静止で残す。回転の再生は書かない。theme: auto は Pages 側。",
        tags=("回転抵抗", "剛体ロータ", "静止投影"),
    )


def vacuum_vs_positive_compare(pack: dict | None = None) -> list:
    data = pack if pack is not None else simulate_zero_and_positive_drag()
    vacuum = data["vacuum"]
    positive = data["positive"]
    return compare_records(
        title="真空と正の回転抵抗",
        caption="同じ I と ω0。左は b = 0、右は b > 0。強い風は左ではない。",
        left={
            "label": "b = 0",
            "tone": "info",
            "verdict": "一定",
            "metrics": {
                "終わりの ω": vacuum["final_omega_rad_s"],
                "終わりの E": vacuum["final_energy_j"],
                "E の相対誤差": vacuum["max_energy_rel_err"],
            },
        },
        right={
            "label": "b > 0",
            "tone": "warning",
            "verdict": "減衰",
            "metrics": {
                "終わりの ω": positive["final_omega_rad_s"],
                "終わりの E": positive["final_energy_j"],
                "E の相対誤差": positive["max_energy_rel_err"],
            },
        },
    )


def drag_table_frames(pack: dict | None = None) -> list:
    data = pack if pack is not None else simulate_zero_and_positive_drag()
    vacuum = data["vacuum"]
    positive = data["positive"]
    return state_frames_records(
        {
            "真空": {
                "b": vacuum["drag_b"],
                "終わりの ω": vacuum["final_omega_rad_s"],
                "終わりの E": vacuum["final_energy_j"],
            },
            "正の抵抗": {
                "b": positive["drag_b"],
                "終わりの ω": positive["final_omega_rad_s"],
                "終わりの E": positive["final_energy_j"],
            },
        },
        title="回転抵抗の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def drag_label_bento(pack: dict | None = None) -> list:
    data = pack if pack is not None else simulate_zero_and_positive_drag()
    vacuum = data["vacuum"]
    positive = data["positive"]
    cases = {
        "受入": [{
            "step": 0,
            "vac_e": vacuum["final_energy_j"],
            "pos_e": positive["final_energy_j"],
            "rel": positive["max_energy_rel_err"],
        }],
    }
    panels = (
        {"id": "vac_e", "y": "vac_e", "label": "真空の終わりの E", "unit": "", "tone": "accent"},
        {"id": "pos_e", "y": "pos_e", "label": "正の抵抗の終わりの E", "unit": ""},
        {"id": "rel", "y": "rel", "label": "正の抵抗の相対誤差", "unit": ""},
    )
    return bento_records(cases, title="回転抵抗の離散受入", panels=panels, columns=3)
