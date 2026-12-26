"""Still projections for ballot-count acceptance (no animation)."""

from __future__ import annotations

from fluidlib import guide_tables
from fluidlib.ballot_lead_sim import simulate_ballot_lead
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


LESSON_STEPS = guide_tables()["steps"]["ballot_lead"]["LESSON_STEPS"]  # 📜 fluidlib/guide_tables.toon


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="開票で赤がリードし続ける", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_ballot_lead()
    frames = data["frames"]
    mid = frames[len(frames) // 2]
    return state_frames_records(
        {
            "開始": {
                "リード": frames[0]["lead"],
                "開票": frames[0]["step"],
                "赤": frames[0]["red_counted"],
                "青": frames[0]["blue_counted"],
            },
            "途中": {
                "リード": mid["lead"],
                "開票": mid["step"],
                "赤": mid["red_counted"],
                "青": mid["blue_counted"],
            },
            "終了": {
                "リード": frames[-1]["lead"],
                "開票": frames[-1]["step"],
                "赤": frames[-1]["red_counted"],
                "青": frames[-1]["blue_counted"],
            },
        },
        title="標本のリード",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_ballot_lead()
    small = simulate_ballot_lead(red_votes=3, blue_votes=1, trials=1, seed=11)
    return compare_records(
        title="票の保存",
        left={
            "label": "51 と 49",
            "metrics": {
                "最終赤": data["frames"][-1]["red_counted"],
                "最終青": data["frames"][-1]["blue_counted"],
            },
            "verdict": "accept" if data["conservation_ok"] else "reject",
        },
        right={
            "label": "3 と 1",
            "metrics": {
                "常時リード": small["always_lead_count"],
                "順序": small["orders"],
            },
            "verdict": "accept" if small["conservation_ok"] and small["always_lead_count"] == 2 else "reject",
        },
        caption="各歩で赤と青の和が開票数に等しいことを受け入れる。",
    )
