"""Two pure tones added sample by sample, their envelope, and the beat they make.

cos(2 pi f1 t) + cos(2 pi f2 t) = 2 cos(pi (f1 - f2) t) cos(pi (f1 + f2) t), so
the loudness swells |f1 - f2| times a second. ``counted_hz`` counts the quiet
moments in the summed samples instead of using that identity.
"""

import math
from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.simulation_inputs import validate_finite, validate_positive_int


def simulate_beat_tone(
    duration_s: float = 1.0,
    steps: int = 4000,
    *,
    f1_hz: float = 440.0,
    f2_hz: float = 444.0,
) -> dict[str, Any]:
    """Sample the sum and its envelope; at least four samples per cycle are required."""
    t_end = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    f1 = validate_finite(f1_hz, "f1_hz", positive=True)
    f2 = validate_finite(f2_hz, "f2_hz", positive=True)
    if n_steps < 4 * max(f1, f2) * t_end:
        raise ValueError("fewer than four samples per cycle; shorten the duration or add steps")
    samples = []
    for step in range(n_steps + 1):
        t = t_end * step / n_steps
        samples.append({
            "time_s": t,
            "sum": math.cos(2 * math.pi * f1 * t) + math.cos(2 * math.pi * f2 * t),
            "envelope": 2 * abs(math.cos(math.pi * (f1 - f2) * t)),
        })
    # Loudness of short windows, about two cycles of the lower tone each.
    width = max(4, round(2 * n_steps / (t_end * min(f1, f2))))
    loud = [math.sqrt(sum(row["sum"] ** 2 for row in samples[at:at + width]) / width)
            for at in range(0, n_steps - width, max(1, width // 2))]
    quiet = [i for i in range(1, len(loud) - 1) if loud[i - 1] > loud[i] <= loud[i + 1] and loud[i] < 0.5]
    span = max(1, width // 2) * t_end / n_steps
    counted = (len(quiet) - 1) / ((quiet[-1] - quiet[0]) * span) if len(quiet) > 1 else None
    return {
        "beat_hz": abs(f1 - f2),
        "counted_hz": counted,
        "samples": numbered_observations(samples),
    }
