"""Bounded continuous-time jump simulation; model state and rates are caller-owned."""
import math
import random
from collections.abc import Mapping

MAX_EVENTS = 1_000_000


def jump_events(state, rates, transition, *, seed, max_events):
    """Yield event receipts for a state-dependent, time-homogeneous jump process.

    rates(state) returns channel -> nonnegative finite hazard. A state with no
    positive hazards is absorbing. transition(state, channel, rng, time)
    returns (new_state, payload); the caller owns state and payload semantics.
    The generator uses one private stdlib RNG. Channels have sorted string IDs;
    a single positive channel consumes no extra random draw for selection.
    Reaching the event budget in a nonabsorbing state raises, rather than
    returning a seemingly complete simulation. Consume the iterator fully to
    check termination. No time-dependent hazards or deterministic events.
    """
    if type(seed) is not int or type(max_events) is not int or not 0 <= max_events <= MAX_EVENTS:
        raise ValueError("integer seed and max_events in 0..1000000 required")
    rng = random.Random(seed)
    time = 0.0
    count = 0
    while True:
        hazards = rates(state)
        if not isinstance(hazards, Mapping) or any(not isinstance(k, str) or not k for k in hazards):
            raise ValueError("rates must map nonempty channel IDs to hazards")
        active = []
        try:
            for channel, rate in sorted(hazards.items()):
                if type(rate) not in (int, float) or not math.isfinite(rate) or rate < 0:
                    raise ValueError("hazards must be finite and nonnegative")
                if rate:
                    active.append((channel, float(rate)))
            total = math.fsum(rate for _, rate in active)
        except OverflowError as exc:
            raise ValueError("hazard total must be finite") from exc
        if not active:
            return
        if count >= max_events:
            raise ValueError("jump event budget exhausted before absorption")
        waiting = rng.expovariate(total)
        next_time = time + waiting
        if not math.isfinite(next_time) or next_time <= time:
            raise ValueError("event time cannot advance finitely")
        channel = active[0][0]
        if len(active) > 1:
            target = rng.random() * total
            cumulative = 0.0
            channel = active[-1][0]
            for name, rate in active:
                cumulative += rate
                if target < cumulative:
                    channel = name
                    break
        state, payload = transition(state, channel, rng, next_time)
        time = next_time
        count += 1
        yield {"event": channel, "waiting": waiting, "time": time, "payload": payload}
