"""Local color/number matching with one canonical record and no UI or clock.

This is a small original two-person matching game, not a full commercial
card game's rules. No action or wild cards, scores, networking, card artwork,
automatic persistence, hidden history, or camera operations. A local handoff
conceals the other hand in the UI; it is not a security boundary against a
person inspecting the application's memory or an explicitly saved full record.
"""
from __future__ import annotations

import random
from typing import Any

from .simulation_inputs import validate_nonnegative_int

COLORS = ("red", "blue", "green", "amber")
CARDS = tuple(range(40))
SCHEMA = "color-number-match/1"
_FIELDS = {"schema", "hands", "draw", "discard", "turn", "phase"}


def card(card_id: int) -> dict[str, Any]:
    """One immutable identity determines both visible attributes."""
    value = validate_nonnegative_int(card_id, "card")
    if value not in CARDS:
        raise ValueError("unknown card")
    return {"id": value, "color": COLORS[value // 10], "number": value % 10}


def matches(first: int, second: int) -> bool:
    a, b = card(first), card(second)
    return a["color"] == b["color"] or a["number"] == b["number"]


def _terminal(record: dict[str, Any]) -> bool:
    hands, discard = record["hands"], record["discard"]
    return (any(not hand for hand in hands) or
            (not record["draw"] and len(discard) == 1 and
             not any(matches(value, discard[-1]) for hand in hands for value in hand)))


def checked(record: dict[str, Any]) -> dict[str, Any]:
    """Validate all 40 unique identities before any transition or presentation."""
    if not isinstance(record, dict) or set(record) != _FIELDS or record["schema"] != SCHEMA:
        raise ValueError("invalid game record")
    hands, draw, discard = (record[key] for key in ("hands", "draw", "discard"))
    if (type(hands) is not list or len(hands) != 2 or any(type(hand) is not list for hand in hands)
            or type(draw) is not list or type(discard) is not list or not discard):
        raise ValueError("invalid piles")
    values = [*hands[0], *hands[1], *draw, *discard]
    if (len(values) != len(CARDS) or any(type(value) is not int or value not in CARDS for value in values)
            or set(values) != set(CARDS)):
        raise ValueError("missing, duplicate or unknown card")
    turn = validate_nonnegative_int(record["turn"], "turn")
    if turn > 1 or record["phase"] not in ("handoff", "play", "finished"):
        raise ValueError("invalid turn/phase")
    if not hands[turn] and not hands[1-turn]:
        raise ValueError("two empty hands")
    if (not hands[1-turn] or ((record["phase"] == "finished") != _terminal(record))):
        raise ValueError("inconsistent finish")
    return {**record, "hands": [hand.copy() for hand in hands],
            "draw": draw.copy(), "discard": discard.copy()}


def new_game(*, rng=None) -> dict[str, Any]:
    """Interactive starts shuffle with system entropy; tests may inject a seeded RNG."""
    deck = list(CARDS)
    (rng if rng is not None else random.SystemRandom()).shuffle(deck)
    return checked({"schema": SCHEMA, "hands": [deck[:5], deck[5:10]],
                    "draw": deck[10:-1], "discard": deck[-1:],
                    "turn": 0, "phase": "handoff"})


def conceal(record: dict[str, Any]) -> dict[str, Any]:
    """Idempotently mask a current hand without advancing the game."""
    state = checked(record)
    if state["phase"] == "play":
        state["phase"] = "handoff"
    return state


def visible(record: dict[str, Any]) -> dict[str, Any]:
    """Only the active revealed hand, public counts, and the discard top."""
    state = checked(record)
    turn, phase = state["turn"], state["phase"]
    top = state["discard"][-1]
    hand = state["hands"][turn] if phase == "play" else []
    winner = next((index for index, pile in enumerate(state["hands"]) if not pile), None)
    return {"turn": turn, "phase": phase, "winner": winner,
            "hand": [dict(card(value), playable=matches(value, top)) for value in hand],
            "counts": [len(pile) for pile in state["hands"]],
            "draw_count": len(state["draw"]), "discard": card(top),
            "can_draw": phase == "play" and bool(state["draw"] or len(state["discard"]) > 1),
            "can_pass": phase == "play" and not state["draw"] and len(state["discard"]) == 1
                        and not any(matches(value, top) for value in hand)}


def act(record: dict[str, Any], operation: str, card_id=None, *, rng=None) -> dict[str, Any]:
    """Return a new record; validation failures never mutate the input.

    A draw consumes a turn, unlike some full commercial matching games.
    Recycle all but the public top if the draw pile is empty. A pass is only
    allowed when neither a draw nor a legal discard is possible.
    """
    state = checked(record)
    phase, turn = state["phase"], state["turn"]
    if operation != "discard" and card_id is not None:
        raise ValueError("unexpected card")
    if phase == "finished":
        raise ValueError("game finished")
    if operation == "reveal" and phase == "handoff":
        return {**state, "phase": "play"}
    if operation == "hide" and phase == "play":
        return conceal(state)
    if phase != "play":
        raise ValueError("reveal current hand first")
    hand, draw, discard = state["hands"][turn], state["draw"], state["discard"]
    if operation == "discard":
        card(card_id)
        if card_id not in hand or not matches(card_id, discard[-1]):
            raise ValueError("card not held or does not match")
        hand.remove(card_id)
        discard.append(card_id)
    elif operation == "draw":
        if not draw:
            if len(discard) == 1:
                raise ValueError("no cards to draw")
            draw.extend(discard[:-1])
            del discard[:-1]
            (rng if rng is not None else random.SystemRandom()).shuffle(draw)
        hand.append(draw.pop())
    elif operation == "pass":
        if draw or len(discard) > 1 or any(matches(value, discard[-1]) for value in hand):
            raise ValueError("can draw or discard")
    else:
        raise ValueError("unknown operation")
    if _terminal(state):
        state["phase"] = "finished"
    else:
        state["turn"] = 1 - turn
        state["phase"] = "handoff"
    return checked(state)
