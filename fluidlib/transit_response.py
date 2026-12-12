"""First-pass response of serial mixed compartments and transport delays."""

from bisect import bisect_left
from collections.abc import Sequence
from math import fsum
from typing import Any

from fluidlib.fixedq import DelayLine, from_q, to_q
from fluidlib.moniac_engine import Network
from fluidlib.simulation_inputs import (
    sample_indices,
    validate_finite,
    validate_nonnegative_int,
    validate_positive_int,
)


def simulate_transit_response(
    mean_times_s: Sequence[float],
    *,
    duration_s: float,
    steps: int,
    delays_s: Sequence[float] | None = None,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Send one unit of passive tracer through a serial path to an outlet.

    Each stage's mean is split between a perfectly mixed compartment and
    an optional pipe delay at its outlet. Delays round to the nearest step;
    the mixed residence time takes the rest of the mean. A delay equal to
    the entire mean models a pipe with no mixing. Quantiles describe
    fractions of the original pulse and are None if the outlet has not
    reached them. The restricted mean integrates the fraction remaining
    up to the end of the observation window.
    """
    duration = validate_finite(duration_s, "duration_s", positive=True)
    n_steps = validate_positive_int(steps, "steps")
    n_samples = validate_nonnegative_int(sample_count, "sample_count")
    dt = duration / n_steps
    if to_q(dt) == 0:
        raise ValueError("step is below the fixed-point time resolution")
    means = [validate_finite(mean, "mean time", positive=True) for mean in mean_times_s]
    if not means:
        raise ValueError("mean_times_s must contain at least one stage")
    requested = [0.0] * len(means) if delays_s is None else delays_s
    if len(requested) != len(means):
        raise ValueError("give one delay per stage")

    delays = []
    mixing_times = []
    fixed_steps = 0
    for mean, value in zip(means, requested):
        delay = validate_finite(value, "transport delay", nonnegative=True)
        if delay > mean:
            raise ValueError("transport delay must not exceed the mean")
        delay_steps = round(validate_finite(delay / dt, "transport delay in steps"))
        if delay == mean:
            mixing_times.append(0.0)
            delays.append(delay_steps * dt)
            fixed_steps += delay_steps
            continue
        delay = delay_steps * dt
        mixing_times.append(validate_finite(mean - delay, "mixing time after rounding", positive=True))
        delays.append(delay)

    mixed_stages = [(tau, delay) for tau, delay in zip(mixing_times, delays) if tau > 0.0]
    net = Network(dt)
    names = [f"stage_{index}" for index in range(len(mixed_stages))] + ["outlet"]
    for index, name in enumerate(names):
        net.tank(name, 1.0, volume=1.0 if index == 0 else 0.0)
    for src, dst, (tau, delay) in zip(names, names[1:], mixed_stages):
        # Delays beyond the window keep all sent tracer in transit.
        net.valve(src, dst, tau=tau, delay=min(delay, (n_steps + 1) * dt))
    result = net.run(duration, trace=("outlet",))
    cumulative = [float(not mixed_stages), *result["trace"]["outlet"]]
    if fixed_steps:
        # Pure path delays commute with passive, linear serial mixing.
        pipe = DelayLine(min(fixed_steps, n_steps + 1))
        sent = arrived = 0
        for i, value in enumerate(cumulative):
            amount = to_q(value)
            arrived += pipe.push(amount - sent)
            sent = amount
            cumulative[i] = from_q(arrived)
        result["conservation_error_q"] = max(result["conservation_error_q"], abs(sent - arrived - pipe.in_transit))

    quantiles = {}
    for percent in (10, 50, 90):
        threshold = percent / 100.0
        index = bisect_left(cumulative, threshold)
        reached = None
        if index == 0 or (not mixed_stages and index < len(cumulative)):
            reached = index * dt
        elif index < len(cumulative):
            before, after = cumulative[index - 1:index + 1]
            reached = dt * (index - 1 + (threshold - before) / (after - before))
        quantiles[f"t{percent}_s"] = reached

    remaining = 1.0 - cumulative[-1]
    restricted_mean = dt * (0.5 * (1.0 + remaining) + fsum(1.0 - x for x in cumulative[1:-1]))
    if not mixed_stages:
        restricted_mean = min(duration, fixed_steps * dt)
    return {
        "dt_s": dt,
        "mixing_times_s": mixing_times,
        "transport_delays_s": delays,
        "remaining_fraction": remaining,
        "restricted_mean_s": restricted_mean,
        "conservation_error_q": result["conservation_error_q"],
        **quantiles,
        "samples": [
            {"t": index * dt, "outlet_fraction": cumulative[index]}
            for index in sorted(sample_indices(n_steps, n_samples))
        ],
    }
