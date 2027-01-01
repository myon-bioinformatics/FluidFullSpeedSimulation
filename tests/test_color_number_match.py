"""Original two-person matching rules: no renderer, camera, score or clock."""
import copy
import random
import pytest

from fluidlib import color_number_match as game


def test_seeded_games_keep_cards_and_hide_handoff():
    for seed in range(200):
        rng = random.Random(seed)
        record = game.new_game(rng=rng)
        assert record == game.new_game(rng=random.Random(seed))
        for _ in range(500):
            before = copy.deepcopy(record)
            view = game.visible(record)
            if view["phase"] == "finished":
                assert view["winner"] in (0, 1, None) and not view["hand"]
                with pytest.raises(ValueError):
                    game.act(record, "draw")
                break
            if view["phase"] == "handoff":
                assert not view["hand"]
                with pytest.raises(ValueError):
                    game.act(record, "draw")
                after = game.act(record, "reveal")
                assert [row["id"] for row in game.visible(after)["hand"]] == record["hands"][record["turn"]]
                assert game.conceal(after) == record and game.conceal(record) == record
            else:
                playable = [row["id"] for row in view["hand"] if row["playable"]]
                outsider = next(value for value in game.CARDS if value not in record["hands"][record["turn"]])
                with pytest.raises(ValueError):
                    game.act(record, "discard", outsider)
                invalid = next((row["id"] for row in view["hand"] if not row["playable"]), None)
                if invalid is not None:
                    with pytest.raises(ValueError):
                        game.act(record, "discard", invalid)
                if playable:
                    after = game.act(record, "discard", playable[0])
                elif view["can_draw"]:
                    after = game.act(record, "draw", rng=rng)
                else:
                    after = game.act(record, "pass")
                if after["phase"] != "finished":
                    assert after["turn"] == 1 - record["turn"] and not game.visible(after)["hand"]
            assert record == before
            assert sorted(after["hands"][0] + after["hands"][1] + after["draw"] + after["discard"]) == list(game.CARDS)
            record = after
        else:
            pytest.fail(f"fixture game did not end: {seed}")


def test_recycle_win_and_invalid_operations():
    record = dict(schema=game.SCHEMA, hands=[[0], [1]], discard=list(range(2,40)),
                  draw=[], turn=0, phase="play")
    before = copy.deepcopy(record)
    after = game.act(record, "draw", rng=random.Random(7))
    assert record == before
    assert after["discard"] == [39] and len(after["draw"]) == 36 and len(after["hands"][0]) == 2
    with pytest.raises(ValueError):
        game.act(record, "pass")
    record = dict(schema=game.SCHEMA, hands=[[0], [1]], draw=list(range(2,39)),
                  discard=[39], turn=0, phase="play")
    with pytest.raises(ValueError):
        game.act(record, "discard", 0)
    record["discard"] = [10]
    record["draw"] = [value for value in range(2,40) if value != 10]
    won = game.act(record, "discard", 0)
    assert game.visible(won)["winner"] == 0 and not game.visible(won)["hand"]
    assert game.conceal(won) == won


@pytest.mark.parametrize("change", ("duplicate", "missing", "boolean", "turn", "phase", "extra"))
def test_invalid_record_never_updates(change):
    record = game.new_game(rng=random.Random(7))
    bad = copy.deepcopy(record)
    if change == "duplicate": bad["hands"][0].append(bad["draw"][0])
    elif change == "missing": bad["draw"].pop()
    elif change == "boolean": bad["hands"][0][0] = True
    elif change == "turn": bad["turn"] = True
    elif change == "phase": bad["phase"] = "finished"
    else: bad["clock"] = 5
    with pytest.raises(ValueError):
        game.checked(bad)
    with pytest.raises(ValueError):
        game.card(True)
    with pytest.raises(ValueError):
        game.card(40)


def test_exhausted_no_match_only_passes_after_reveal():
    # The other player holds every match for the public amber 9.
    unmatched = [value for value in game.CARDS if value != 39 and not game.matches(value, 39)]
    matched = [value for value in game.CARDS if value != 39 and game.matches(value, 39)]
    record = dict(schema=game.SCHEMA, hands=[unmatched, matched], draw=[],
                  discard=[39], turn=0, phase="handoff")
    record = game.checked(record)
    before = copy.deepcopy(record)
    assert game.visible(record)["hand"] == []
    for operation, card_id in (("draw", None), ("discard", unmatched[0]), ("pass", None),
                               ("hide", None), ("reveal", 0)):
        with pytest.raises(ValueError):
            game.act(record, operation, card_id)
        assert record == before
    ready = game.act(record, "reveal")
    assert game.visible(ready)["can_pass"] and not game.visible(ready)["can_draw"]
    with pytest.raises(ValueError):
        game.act(ready, "draw")
    with pytest.raises(ValueError):
        game.act(ready, "discard", False)
    passed = game.act(ready, "pass")
    assert passed["turn"] == 1 and passed["phase"] == "handoff"
    assert passed["hands"] == before["hands"] and passed["discard"] == before["discard"]
    other = game.act(passed, "reveal")
    assert not game.visible(other)["can_pass"] and not game.visible(other)["can_draw"]
    with pytest.raises(ValueError):
        game.act(other, "pass")
    played = game.act(other, "discard", matched[0])
    assert played["discard"][-1] == matched[0] and played["turn"] == 0

def action_state(hand, other, top, *, draw=None, phase="play", wild_color=None):
    rest = [value for value in game.ACTION_CARDS if value not in [*hand, *other, top]]
    draw = rest if draw is None else draw
    discard = [value for value in rest if value not in draw] + [top]
    return game.checked(dict(schema=game.ACTION_SCHEMA, hands=[hand, other],
                             draw=draw, discard=discard, turn=0, phase=phase, wild_color=wild_color))


@pytest.mark.parametrize("special", (40, 41, 42))
def test_action_turns_and_penalty(special):
    state = action_state([special, 1], [10, 11], 0)
    old = copy.deepcopy(state)
    after = game.act(state, "discard", special, rng=random.Random(8))
    assert state == old and after["turn"] == 0 and after["phase"] == "handoff"
    assert game.visible(after)["hand"] == []
    assert after["hands"][0] == [1]
    assert len(after["hands"][1]) == (4 if special == 42 else 2)
    assert after["discard"][-1] == special and after["wild_color"] is None
    with pytest.raises(ValueError):
        game.act(after, "discard", 1)
    assert game.act(after, "reveal")["hands"][0] == [1]
    assert game.card(special, mode="actions")["action"] == game.ACTIONS[special-40]
    assert game.matches(special+3, special, mode="actions")
    assert not game.matches(special+4 if special != 42 else 43, special, mode="actions")


def test_wild_requires_explicit_color_and_masked_handoff():
    state = action_state([52, 1], [10, 20, 53], 0)
    before = copy.deepcopy(state)
    for color in (None, "pink", True, {}, ""):
        with pytest.raises(ValueError):
            game.act(state, "discard", 52, color=color)
        assert state == before
    for operation in ("cancel", "draw", "reveal", "hide", "pass"):
        with pytest.raises(ValueError):
            game.act(state, operation, color="blue")
        assert state == before
    after = game.act(state, "discard", 52, color="blue")
    public = game.visible(after)
    assert after["turn"] == 1 and not public["hand"] and public["wild_color"] == "blue"
    assert "hands" not in public and "draw" not in public
    ready = game.act(after, "reveal")
    assert game.conceal(ready) == after
    assert {row["id"]: row["playable"] for row in game.visible(ready)["hand"]} == {10: True, 20: False, 53: True}
    with pytest.raises(ValueError):
        game.act(ready, "discard", 20)
    with pytest.raises(ValueError):
        game.act(ready, "discard", 10, color="red")
    changed = game.act(ready, "discard", 10)
    assert changed["wild_color"] is None and changed["turn"] == 0
    assert game.matches(20, 10, mode="actions") and not game.matches(21, 10, mode="actions")


def test_draw_two_exhaustion_recycle_and_last_card():
    # The previous public top is the only available card. Never take the new top.
    other = [value for value in game.ACTION_CARDS if value not in (42, 1, 0)]
    record = action_state([42, 1], other, 0, draw=[])
    after = game.act(record, "discard", 42, rng=random.Random(3))
    assert after["hands"][1] == other + [0] and after["discard"] == [42] and not after["draw"]
    # One draw already available and older discards fill the rest atomically.
    state = action_state([42], [1], 0, draw=[2])
    before = copy.deepcopy(state)
    won = game.act(state, "discard", 42, rng=random.Random(3))
    assert state == before and won["phase"] == "finished" and game.visible(won)["winner"] == 0
    assert len(won["hands"][1]) == 3 and 2 in won["hands"][1] and won["discard"] == [42]
    assert not game.visible(won)["hand"]


@pytest.mark.parametrize("change", ("schema", "missing", "duplicate", "boolean", "wild", "extra", "invalid_mode"))
def test_action_invalid_schema_and_piles(change):
    state = game.new_game(mode="actions", rng=random.Random(5))
    bad = copy.deepcopy(state)
    if change == "schema": bad["schema"] = game.SCHEMA
    elif change == "missing": bad["draw"].pop()
    elif change == "duplicate": bad["draw"][0] = bad["hands"][0][0]
    elif change == "boolean": bad["hands"][0][0] = False
    elif change == "wild": bad["wild_color"] = "red"  # start is numeric
    elif change == "extra": bad["pending_penalty"] = 2
    else: bad["schema"] = "invalid"
    before = copy.deepcopy(bad)
    with pytest.raises(ValueError):
        game.checked(bad)
    with pytest.raises(ValueError):
        game.act(bad, "reveal")
    assert bad == before
    for card_id in (True, 56, -1, 4.5):
        with pytest.raises(ValueError):
            game.card(card_id, mode="actions")
    for mode in ("other", True, None):
        with pytest.raises(ValueError):
            game.new_game(mode=mode)


def test_seeded_action_games_preserve_deck_and_private_handoffs():
    for seed in range(250):
        rng = random.Random(seed)
        record = game.new_game(mode="actions", rng=rng)
        assert record == game.new_game(mode="actions", rng=random.Random(seed))
        assert record["discard"][0] in game.CARDS and record["wild_color"] is None
        for _ in range(1200):
            before = copy.deepcopy(record)
            view = game.visible(record)
            if view["phase"] == "finished":
                assert not view["hand"] and view["winner"] in (0, 1, None)
                break
            if view["phase"] == "handoff":
                assert not view["hand"]
                with pytest.raises(ValueError): game.act(record, "draw")
                after = game.act(record, "reveal")
                assert game.conceal(after) == before
            else:
                assert [row["id"] for row in view["hand"]] == record["hands"][record["turn"]]
                playable = [row for row in view["hand"] if row["playable"]]
                if playable:
                    selected = playable[rng.randrange(len(playable))]
                    color = rng.choice(game.COLORS) if selected.get("action") == "wild" else None
                    after = game.act(record, "discard", selected["id"], color=color, rng=rng)
                    if after["phase"] != "finished":
                        expect_turn = record["turn"] if selected.get("action") in game.ACTIONS else 1-record["turn"]
                        assert after["turn"] == expect_turn and not game.visible(after)["hand"]
                else:
                    after = game.act(record, "draw" if view["can_draw"] else "pass", rng=rng)
            assert record == before
            assert sorted(sum(after["hands"], []) + after["draw"] + after["discard"]) == list(game.ACTION_CARDS)
            record = after
        else:
            pytest.fail(f"action fixture did not end: {seed}")
