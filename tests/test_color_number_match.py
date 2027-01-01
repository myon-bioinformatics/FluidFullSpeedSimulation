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
