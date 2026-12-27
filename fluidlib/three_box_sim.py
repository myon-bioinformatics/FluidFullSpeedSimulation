"""RK4 simulation for three stores in a row, A <-> B -> C, with first-order rates.

The same balance describes an oral dose (gut, blood, urine), a decay chain
(parent, daughter, stable), two rooms and the outside, and carbon in the air,
the surface sea and the deep sea. The caller names the stores and their units;
rates are per unit of the caller's time. Not a dosing or climate forecast.
"""

from typing import Any

from fluidlib.observation_axis import numbered_observations
from fluidlib.rk4 import rk4_step
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_three_box(
    duration: float = 24.0,
    steps: int = 960,
    *,
    a0: float = 100.0,
    b0: float = 0.0,
    c0: float = 0.0,
    k_ab: float = 1.0,
    k_ba: float = 0.0,
    k_bc: float = 0.2,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Integrate A' = -k_ab A + k_ba B, B' = k_ab A - (k_ba + k_bc) B, C' = k_bc B."""
    t_end = validate_finite(duration, "duration", nonnegative=True)
    n_steps = validate_positive_int(steps, "steps")
    state = tuple(validate_finite(value, name, nonnegative=True)
                  for value, name in ((a0, "a0"), (b0, "b0"), (c0, "c0")))
    ab = validate_finite(k_ab, "k_ab", nonnegative=True)
    ba = validate_finite(k_ba, "k_ba", nonnegative=True)
    bc = validate_finite(k_bc, "k_bc", nonnegative=True)
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dt = t_end / n_steps
    if (ab + ba + bc) * dt > 1.0:
        raise ValueError("the step is too long for these rates; increase steps")

    def rhs(_t: float, s: tuple[float, ...]) -> tuple[float, float, float]:
        out, back, on = ab * s[0], ba * s[1], bc * s[1]
        return back - out, out - back - on, on

    total = sum(state)
    worst = 0.0
    wanted = sample_indices(n_steps, n_samples)
    samples: list[dict[str, float]] = []
    for step in range(n_steps + 1):
        if step:
            state = rk4_step(rhs, (step - 1) * dt, state, dt)
            worst = max(worst, abs(sum(state) - total))
        if step in wanted:
            samples.append({"t": step * dt, "a": state[0], "b": state[1], "c": state[2]})
    return {
        "a": state[0],
        "b": state[1],
        "c": state[2],
        "initial_total": total,
        "max_total_error": worst,
        "samples": numbered_observations(samples),
    }
