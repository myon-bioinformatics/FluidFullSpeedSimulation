"""Discrete ballot-count acceptance (stdlib, no animation).

Red and blue votes are counted in a random order without replacement.
Each red vote raises the lead by one and each blue vote lowers it by
one. Red leads for the whole count only when every prefix lead stays
positive. The counted votes stay equal to the step, and the final
counts stay equal to the declared totals.

When the number of orders is small the module enumerates every order.
The 51 versus 49 count is sampled. Exact ballot probabilities stay in
Aoi. The Brownian reflection closed forms stay in SciSeqInfSuites.
"""

from __future__ import annotations

import math, random
from itertools import combinations

from fluidlib.simulation_inputs import validate_positive_int


EXACT_ORDER_LIMIT = 20000
VIDEO_RED = 51
VIDEO_BLUE = 49


def _seed(value: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError("seed must be a nonnegative integer")
    return value


def _vote_counts(red_votes: int, blue_votes: int) -> tuple[int, int]:
    red = validate_positive_int(red_votes, "red_votes")
    blue = validate_positive_int(blue_votes, "blue_votes")
    return red, blue


def lead_path(order: tuple[int, ...]) -> tuple[int, ...]:
    """Return the lead after each vote. ``1`` is red and ``0`` is blue."""
    lead = 0
    path = []
    for vote in order:
        if vote not in (0, 1):
            raise ValueError("each vote must be 0 or 1")
        lead += 1 if vote == 1 else -1
        path.append(lead)
    return tuple(path)


def always_leads(path: tuple[int, ...]) -> bool:
    return bool(path) and all(lead > 0 for lead in path)


def first_tie_index(path: tuple[int, ...]) -> int | None:
    for index, lead in enumerate(path):
        if lead == 0:
            return index
    return None


def reflect_prefix(order: tuple[int, ...], tie_index: int) -> tuple[int, ...]:
    """Swap red and blue on the prefix through the first tie."""
    if tie_index < 0 or tie_index >= len(order):
        raise ValueError("tie_index must land on the order")
    flipped = tuple(1 - vote for vote in order[: tie_index + 1])
    return flipped + order[tie_index + 1 :]


def _orders(red: int, blue: int):
    total = red + blue
    for positions in combinations(range(total), red):
        chosen = set(positions)
        yield tuple(1 if index in chosen else 0 for index in range(total))


def _classify(order: tuple[int, ...]) -> dict[str, int | bool]:
    path = lead_path(order)
    tie = first_tie_index(path)
    return {
        "starts_red": order[0] == 1,
        "starts_blue": order[0] == 0,
        "tied": tie is not None,
        "always_leads": always_leads(path),
        "red_then_tie": order[0] == 1 and tie is not None,
    }


def enumerate_ballot(red_votes: int, blue_votes: int) -> dict:
    """Classify every counting order when the order count is small."""
    red, blue = _vote_counts(red_votes, blue_votes)
    order_count = math.comb(red + blue, red)
    if order_count > EXACT_ORDER_LIMIT:
        raise ValueError("order count exceeds the exact enumeration limit")
    always = 0
    starts_blue = 0
    red_then_tie = 0
    conservation_ok = True
    for order in _orders(red, blue):
        row = _classify(order)
        always += int(row["always_leads"])
        starts_blue += int(row["starts_blue"])
        red_then_tie += int(row["red_then_tie"])
        if sum(order) != red or len(order) - sum(order) != blue:
            conservation_ok = False
    return {
        "schema": "ballot-lead-exact/v1",
        "red_votes": red,
        "blue_votes": blue,
        "orders": order_count,
        "always_lead_orders": always,
        "starts_blue_orders": starts_blue,
        "red_then_tie_orders": red_then_tie,
        "always_lead_fraction": always / order_count,
        "reflection_ok": starts_blue == red_then_tie,
        "conservation_ok": conservation_ok,
    }


def _sample_order(red: int, blue: int, rng: random.Random) -> tuple[int, ...]:
    votes = [1] * red + [0] * blue
    rng.shuffle(votes)
    return tuple(votes)


def _frames(order: tuple[int, ...]) -> list[dict]:
    path = lead_path(order)
    frames = [{"step": 0, "red_counted": 0, "blue_counted": 0, "lead": 0}]
    red_counted = 0
    blue_counted = 0
    for step, vote in enumerate(order, start=1):
        if vote == 1:
            red_counted += 1
        else:
            blue_counted += 1
        frames.append({
            "step": step,
            "red_counted": red_counted,
            "blue_counted": blue_counted,
            "lead": path[step - 1],
        })
    return frames


def simulate_ballot_lead(
    *,
    red_votes: int = VIDEO_RED,
    blue_votes: int = VIDEO_BLUE,
    trials: int = 4000,
    seed: int = 11,
) -> dict:
    """Count random orders and record one sample lead path."""
    red, blue = _vote_counts(red_votes, blue_votes)
    count = validate_positive_int(trials, "trials")
    rng = random.Random(_seed(seed))
    order_count = math.comb(red + blue, red)
    exact = None
    if order_count <= EXACT_ORDER_LIMIT:
        exact = enumerate_ballot(red, blue)
        always = exact["always_lead_orders"]
        starts_blue = exact["starts_blue_orders"]
        red_then_tie = exact["red_then_tie_orders"]
        sampled = order_count
        method = "exact"
    else:
        always = 0
        starts_blue = 0
        red_then_tie = 0
        for _ in range(count):
            row = _classify(_sample_order(red, blue, rng))
            always += int(row["always_leads"])
            starts_blue += int(row["starts_blue"])
            red_then_tie += int(row["red_then_tie"])
        sampled = count
        method = "sample"

    sample_order = _sample_order(red, blue, random.Random(_seed(seed)))
    frames = _frames(sample_order)
    conservation_ok = all(
        frame["red_counted"] + frame["blue_counted"] == frame["step"] for frame in frames
    ) and frames[-1]["red_counted"] == red and frames[-1]["blue_counted"] == blue
    if exact is not None:
        conservation_ok = conservation_ok and exact["conservation_ok"]

    return {
        "schema": "ballot-lead/v1",
        "red_votes": red,
        "blue_votes": blue,
        "trials": sampled,
        "seed": seed,
        "method": method,
        "orders": order_count,
        "always_lead_count": always,
        "starts_blue_count": starts_blue,
        "red_then_tie_count": red_then_tie,
        "always_lead_fraction": always / sampled,
        "sample_always_leads": always_leads(lead_path(sample_order)),
        "sample_final_lead": frames[-1]["lead"],
        "conservation_ok": conservation_ok,
        "frames": frames,
        "animation_played": False,
    }
