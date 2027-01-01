"""Local color/number matching with one canonical record and no UI or clock.

This is a small original two-person matching game, not a full commercial
card game's rules. The original 40-card mode is unchanged; optional action
cards have explicitly simplified local rules. No scores, networking, card
artwork, automatic persistence, hidden history, or camera operations. A local handoff
conceals the other hand in the UI; it is not a security boundary against a
person inspecting the application's memory or an explicitly saved full record.
"""
from __future__ import annotations

import random
from typing import Any

from .simulation_inputs import validate_nonnegative_int

COLORS = ("red", "blue", "green", "amber")
CARDS = tuple(range(40))
ACTION_CARDS = tuple(range(56))
ACTIONS = ("skip", "reverse", "draw-two")
SCHEMA = "color-number-match/1"
ACTION_SCHEMA = "color-number-match/actions-1"
_FIELDS = {"schema", "hands", "draw", "discard", "turn", "phase"}


def _mode(record):
    return "actions" if record["schema"] == ACTION_SCHEMA else "basic"


def _deck(mode):
    if mode == "basic":
        return CARDS
    if mode == "actions":
        return ACTION_CARDS
    raise ValueError("unknown card mode")


def card(card_id: int, *, mode="basic") -> dict[str, Any]:
    """One immutable identity determines its visible attributes in either mode."""
    value = validate_nonnegative_int(card_id, "card")
    if value not in _deck(mode):
        raise ValueError("unknown card")
    if value in CARDS:
        return {"id": value, "color": COLORS[value // 10], "number": value % 10}
    if value < 52:
        color, action = divmod(value - 40, len(ACTIONS))
        return {"id": value, "color": COLORS[color], "action": ACTIONS[action]}
    return {"id": value, "color": None, "action": "wild"}


def matches(first: int, second: int, *, mode="basic", wild_color=None) -> bool:
    a, b = card(first, mode=mode), card(second, mode=mode)
    if b.get("action") == "wild":
        if wild_color not in COLORS:
            raise ValueError("choose a wild color")
    elif wild_color is not None:
        raise ValueError("unexpected wild color")
    if mode == "basic":
        return a["color"] == b["color"] or a["number"] == b["number"]
    return (a.get("action") == "wild" or a["color"] == (wild_color or b["color"])
            or ("number" in a and a["number"] == b.get("number"))
            or ("action" in a and a["action"] == b.get("action")))


def _playable(record, value):
    return matches(value, record["discard"][-1], mode=_mode(record),
                   wild_color=record.get("wild_color"))


def _terminal(record: dict[str, Any]) -> bool:
    hands, discard = record["hands"], record["discard"]
    return (any(not hand for hand in hands) or
            (not record["draw"] and len(discard) == 1 and
             not any(_playable(record, value) for hand in hands for value in hand)))


def checked(record: dict[str, Any]) -> dict[str, Any]:
    """Validate all mode-specific unique identities before transition or presentation."""
    if not isinstance(record, dict) or record.get("schema") not in (SCHEMA, ACTION_SCHEMA):
        raise ValueError("invalid game record")
    mode = _mode(record)
    fields = _FIELDS | {"wild_color"} if mode == "actions" else _FIELDS
    if set(record) != fields:
        raise ValueError("invalid game record")
    deck = _deck(mode)
    hands, draw, discard = (record[key] for key in ("hands", "draw", "discard"))
    if (type(hands) is not list or len(hands) != 2 or any(type(hand) is not list for hand in hands)
            or type(draw) is not list or type(discard) is not list or not discard):
        raise ValueError("invalid piles")
    values = [*hands[0], *hands[1], *draw, *discard]
    if (len(values) != len(deck) or any(type(value) is not int or value not in deck for value in values)
            or set(values) != set(deck)):
        raise ValueError("missing, duplicate or unknown card")
    if mode == "actions":
        color, wild = record["wild_color"], card(discard[-1], mode=mode).get("action") == "wild"
        if (wild and color not in COLORS) or (not wild and color is not None):
            raise ValueError("invalid wild color")
    turn = validate_nonnegative_int(record["turn"], "turn")
    if turn > 1 or record["phase"] not in ("handoff", "play", "finished"):
        raise ValueError("invalid turn/phase")
    if not hands[turn] and not hands[1-turn]:
        raise ValueError("two empty hands")
    if (not hands[1-turn] or ((record["phase"] == "finished") != _terminal(record))):
        raise ValueError("inconsistent finish")
    return {**record, "hands": [hand.copy() for hand in hands],
            "draw": draw.copy(), "discard": discard.copy()}


def new_game(*, rng=None, mode="basic") -> dict[str, Any]:
    """Interactive starts shuffle with system entropy; tests may inject a seeded RNG."""
    deck = list(_deck(mode))
    (rng if rng is not None else random.SystemRandom()).shuffle(deck)
    if mode == "actions":
        # Start from a numeric card; no unannounced action or color choice.
        index = next(i for i in range(len(deck)-1, -1, -1) if deck[i] in CARDS)
        deck[index], deck[-1] = deck[-1], deck[index]
    return checked({"schema": ACTION_SCHEMA if mode == "actions" else SCHEMA,
                    "hands": [deck[:5], deck[5:10]], "draw": deck[10:-1], "discard": deck[-1:],
                    "turn": 0, "phase": "handoff",
                    **({"wild_color": None} if mode == "actions" else {})})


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
    mode = _mode(state)
    return {"turn": turn, "phase": phase, "winner": winner,
            "hand": [dict(card(value, mode=mode), playable=_playable(state, value)) for value in hand],
            "counts": [len(pile) for pile in state["hands"]],
            "draw_count": len(state["draw"]), "discard": card(top, mode=mode),
            "can_draw": phase == "play" and bool(state["draw"] or len(state["discard"]) > 1),
            "can_pass": phase == "play" and not state["draw"] and len(state["discard"]) == 1
                        and not any(_playable(state, value) for value in hand),
            **({"mode": mode, "wild_color": state["wild_color"]} if mode == "actions" else {})}


def _take(state, player, count, rng):
    """Draw at most count, recycling all but the top when necessary."""
    draw, discard = state["draw"], state["discard"]
    taken = 0
    for _ in range(count):
        if not draw:
            if len(discard) == 1:
                break
            draw.extend(discard[:-1])
            del discard[:-1]
            (rng if rng is not None else random.SystemRandom()).shuffle(draw)
        state["hands"][player].append(draw.pop())
        taken += 1
    return taken


def act(record: dict[str, Any], operation: str, card_id=None, *, rng=None, color=None) -> dict[str, Any]:
    """Return a new record; validation failures never mutate the input.

    A draw consumes a turn, unlike some full commercial matching games.
    Recycle all but the public top if the draw pile is empty. A pass is only
    allowed when neither a draw nor a legal discard is possible.
    Optional two-player action rules: skip/reverse retain the next turn;
    draw-two takes up to two available cards for the other player and skips.
    Wild requires a chosen color. No penalty stacking or extra draw turn.
    """
    state = checked(record)
    phase, turn = state["phase"], state["turn"]
    mode = _mode(state)
    if operation != "discard" and card_id is not None:
        raise ValueError("unexpected card")
    if operation != "discard" and color is not None:
        raise ValueError("unexpected color")
    if phase == "finished":
        raise ValueError("game finished")
    if operation == "reveal" and phase == "handoff":
        return {**state, "phase": "play"}
    if operation == "hide" and phase == "play":
        return conceal(state)
    if phase != "play":
        raise ValueError("reveal current hand first")
    hand, draw, discard = state["hands"][turn], state["draw"], state["discard"]
    next_turn = 1 - turn
    if operation == "discard":
        played = card(card_id, mode=mode)
        action = played.get("action")
        if card_id not in hand or not _playable(state, card_id):
            raise ValueError("card not held or does not match")
        if (action == "wild" and color not in COLORS) or (action != "wild" and color is not None):
            raise ValueError("invalid wild color")
        hand.remove(card_id)
        discard.append(card_id)
        if mode == "actions":
            state["wild_color"] = color
            if action in ACTIONS:
                next_turn = turn   # exactly two players; reverse is a skip
                if action == "draw-two":
                    _take(state, 1-turn, 2, rng)
    elif operation == "draw":
        if not _take(state, turn, 1, rng):
            raise ValueError("no cards to draw")
    elif operation == "pass":
        if draw or len(discard) > 1 or any(_playable(state, value) for value in hand):
            raise ValueError("can draw or discard")
    else:
        raise ValueError("unknown operation")
    if _terminal(state):
        state["phase"] = "finished"
    else:
        state["turn"] = next_turn
        state["phase"] = "handoff"
    return checked(state)
