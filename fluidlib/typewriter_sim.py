"""Discrete typewriter feed acceptance (stdlib, no animation).

Each key takes one tile from the magazine, turns it by a quarter turn,
seats it in the current column, and advances the board by one cell.
Tiles are conserved: magazine plus seated tiles stays equal to the
starting magazine. Drop time and the rubber band live in
SciSeqInfSuites. The quarter-turn identity lives in Aoi.
"""

from __future__ import annotations

import json

from fluidlib.simulation_inputs import validate_positive_int


def _text(value: str) -> str:
    if not isinstance(value, str) or value == "":
        raise ValueError("text must be a nonempty string")
    if any(character.isspace() for character in value):
        raise ValueError("text must not contain whitespace")
    return value


def type_text(text: str = "TEAM", *, columns: int = 8, magazine: int = 8) -> dict:
    letters = _text(text)
    width = validate_positive_int(columns, "columns")
    stock = validate_positive_int(magazine, "magazine")
    if len(letters) > width or len(letters) > stock:
        raise ValueError("text does not fit the board or the magazine")
    board = [""] * width
    remaining = stock
    frames = [{
        "typed": 0,
        "column": 0,
        "magazine": remaining,
        "seated": 0,
        "turned": False,
    }]
    for index, letter in enumerate(letters):
        remaining -= 1
        board[index] = letter
        frames.append({
            "typed": index + 1,
            "column": index + 1,
            "magazine": remaining,
            "seated": index + 1,
            "turned": True,
            "letter": letter,
        })
    seated = sum(1 for cell in board if cell)
    return {
        "schema": "typewriter-feed/v1",
        "text": letters,
        "columns": width,
        "magazine_start": stock,
        "magazine": remaining,
        "seated": seated,
        "column": len(letters),
        "board": board,
        "conservation_ok": remaining + seated == stock,
        "advance_ok": len(letters) == frames[-1]["column"],
        "frames": frames,
    }


def validate_typewriter_result(result: dict) -> None:
    """Reject a damaged v1 record, including a forged success flag or missing middle state.

    The feed is deterministic: replay its small discrete input through its
    owner, then compare the whole JSON record (not Python's bool/int equality).
    Do not repair the supplied record or invent missing observations.
    """
    if not isinstance(result, dict) or not isinstance(result.get("frames"), list) or not isinstance(result.get("board"), list):
        raise ValueError("typewriter result must contain its complete board and frames")
    try:
        expected = type_text(result["text"], columns=result["columns"], magazine=result["magazine_start"])
        actual = json.dumps(result, sort_keys=True, allow_nan=False)
        canonical = json.dumps(expected, sort_keys=True, allow_nan=False)
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("invalid typewriter result") from exc
    if actual != canonical:
        raise ValueError("typewriter result differs from the discrete feed")
