"""Give an observation walk a step axis, and 1/Δt when a clock advances.
from .observation_axis import numbered_observations

A row that already records ``step`` keeps that value, unless every step is a
nonnegative whole number and the sequence strictly increases, in which case
the step is stored as an integer. A missing step becomes the sample index so
a chart can advance without a timeline. ``rate`` is 1/Δt on the first
increasing clock among the known time fields.
"""

TIME_KEYS = ("time_s", "t_s", "t", "time_h", "time_min")


def numbered_observations(rows):
    if not isinstance(rows, (list, tuple)):
        raise ValueError("observations must be a sequence")
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("each observation must be a mapping")
    prepared = []
    previous_time = None
    time_key = None
    if rows:
        for key in TIME_KEYS:
            if key in rows[0]:
                time_key = key
                break
    steps = [row.get("step") for row in rows]
    usable = bool(rows) and all(
        isinstance(step, (int, float)) and not isinstance(step, bool)
        and float(step).is_integer() and step >= 0
        for step in steps
    ) and all(later > earlier for earlier, later in zip(steps, steps[1:]))
    for index, row in enumerate(rows):
        item = dict(row)
        if "step" not in item:
            item["step"] = index
        elif usable:
            item["step"] = int(item["step"])
        if time_key is not None:
            rate = None
            moment = item.get(time_key)
            if (
                previous_time is not None
                and isinstance(moment, (int, float)) and not isinstance(moment, bool)
                and moment > previous_time
            ):
                rate = 1.0 / (moment - previous_time)
            if isinstance(moment, (int, float)) and not isinstance(moment, bool):
                previous_time = moment
            item["rate"] = rate
        prepared.append(item)
    return prepared
