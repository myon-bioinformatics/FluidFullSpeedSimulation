"""Still projections of the boot, LINE, and IC-card walks.

The shorts print no timeline. Each chart uses the step count as its
horizontal axis. Progress is dimensionless. Hops with a positive duration
are also drawn with ``1 / t`` on the vertical axis. No animation.
"""

from __future__ import annotations

from .situation_transition_sim import simulate_situations
from .timeline import state_frames_records, timeline_records


def _progress_rows(frames: list[dict]) -> list[dict]:
    return [{"step": frame["step"], "progress": frame["progress"]} for frame in frames]


def _rate_rows(frames: list[dict]) -> list[dict]:
    rows = []
    for frame in frames:
        rate = frame["rate_per_s"]
        if rate is None:
            continue
        rows.append({"step": frame["step"], "rate_per_s": rate})
    return rows


def situation_step_records(result: dict | None = None) -> list:
    """Progress against the dimensionless step axis for all three walks."""
    data = simulate_situations() if result is None else result
    cases = {
        "起動": _progress_rows(data["pc_boot"]["frames"]),
        "LINE": _progress_rows(data["line"]["frames"]),
        "ICカード": _progress_rows(data["ic_card"]["frames"]),
    }
    # The three walks have different lengths, so each chart keeps its own grid.
    records = []
    for name, rows in cases.items():
        records.extend(timeline_records(
            {name: rows},
            y="progress",
            label="進捗",
            unit="",
            x="step",
            x_label="ステップ",
        ))
    return records


def situation_rate_records(result: dict | None = None) -> list:
    """``1 / t`` against step, only for hops whose duration is positive."""
    data = simulate_situations() if result is None else result
    records = []
    for name, key in (("起動", "pc_boot"), ("LINE", "line"), ("ICカード", "ic_card")):
        rows = _rate_rows(data[key]["frames"])
        if not rows:
            continue
        records.extend(timeline_records(
            {name: rows},
            y="rate_per_s",
            label="1/t",
            unit="1/s",
            x="step",
            x_label="ステップ",
        ))
    return records


def card_state_frames(result: dict | None = None) -> list:
    """IC-card states fit the still-frame limit. Boot and LINE are longer charts."""
    data = simulate_situations() if result is None else result
    states = {}
    for frame in data["ic_card"]["frames"]:
        states[f'{frame["step"]} {frame["state"]}'] = {
            "ステップ": float(frame["step"]),
            "進捗": float(frame["progress"]),
        }
    return state_frames_records(states, title="ICカードの遷移", guide=True)
