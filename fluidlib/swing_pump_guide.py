"""Still projections for the swing-pump short (no animation)."""

from __future__ import annotations

from .swing_pump_sim import simulate_swing_pump
from .timeline import state_frames_records


def swing_pump_state_frames(result: dict | None = None) -> list:
    res = simulate_swing_pump() if result is None else result
    states = {
        "開始": {"振れ角 rad": float(res["theta0_rad"]), "周期": 0.0},
    }
    for frame in res["frames"]:
        if frame["cycle"] in (1, 4, 5):
            states[f"{frame['cycle']} 回目"] = {
                "振れ角 rad": float(frame["amplitude_rad"]),
                "周期": float(frame["cycle"]),
            }
    return state_frames_records(states, title="ブランコの振れ角", unit="rad")
