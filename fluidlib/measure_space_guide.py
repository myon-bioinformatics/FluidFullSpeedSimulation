"""Still projection of the measure-space construction lesson (no animation).

Outer measure is evaluated from above: covers contain the set, so covering
sums are upper bounds and the outer measure is their infimum.
"""

from fluidlib import guide_tables
from fluidlib.timeline import lesson_frames_records

# Hand-stepped lesson copy. STEP 06 uses 上から (author correction vs. 下から).
MEASURE_SPACE_STEPS = guide_tables()["steps"]["measure_space"]["MEASURE_SPACE_STEPS"]  # 📜 fluidlib/guide_tables.toon

OUTER_MEASURE_STEP = "06 外測度"


def measure_space_guide_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Return portable ``frames`` for the measure-space lesson (hand-stepped)."""
    return lesson_frames_records(
        MEASURE_SPACE_STEPS, title="測度空間をつくる", guide=guide, tabs=tabs)


def outer_measure_lines() -> tuple[str, ...]:
    """Lesson lines for the outer-measure step (always evaluated from above)."""
    return MEASURE_SPACE_STEPS[OUTER_MEASURE_STEP]
