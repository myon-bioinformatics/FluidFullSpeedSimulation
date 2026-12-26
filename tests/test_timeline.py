"""Compare actual integer, RK4 and fixed-point observations without a renderer dependency."""

import math
import unittest

from fluidlib.atom_fluid import simulate_atom_fluid
from fluidlib.daniell_cell import simulate_daniell_cell
from fluidlib.fluid_coupling import simulate_fluid_coupling
from fluidlib.moniac_engine import Network
from fluidlib.organ_system_network import simulate_organ_network
from fluidlib.timeline import (
    bento_records,
    card_board_group_records,
    card_board_layout_compare_records,
    card_board_records,
    case_card_board_records,
    case_compare_records,
    compare_records,
    guide_views,
    layout_compare_records,
    shared_address_bento_records,
    shared_address_records,
    state_frames_records,
    state_transition_area_records,
    still_frames_records,
    template_doc_main,
    timeline_chart,
    timeline_records,
    transition_area_records,
    timeline_views,
)


class TimelineTests(unittest.TestCase):
    def test_ion_inventory_including_initial_and_stopped_steps(self):
        histories = {}
        for kind in ("none", "impermeable", "porous"):
            rows = simulate_daniell_cell(kind, include_initial=True)["history"]
            self.assertEqual(rows[1:], simulate_daniell_cell(kind)["history"])
            histories[kind] = rows
        opts = dict(y="cu2_cathode", label="Cu²⁺", unit="パケット")
        chart = timeline_chart(histories, **opts, decrease=True)
        self.assertEqual(chart["axes"]["x"]["unit"], "")
        self.assertEqual(chart["axes"]["y"]["unit"], "パケット")
        for s, rate in zip(chart["series"], (4, 0, 2), strict=True):
            self.assertEqual(s["x"], list(range(21)))
            self.assertEqual(s["y"], [min(rate * i, 40) if rate else int(i > 0) for i in range(21)])
        so4 = timeline_chart(histories, y=("so4_anode", "so4_cathode"), label="SO₄²⁻", unit="packet")
        for s in so4["series"]:
            self.assertEqual(s["y"], [80] * 21)
        self.assertEqual(simulate_daniell_cell("porous", initial_cu_ion=7, include_initial=True)
                         ["history"][0]["cu2_cathode"], 7)
        with self.assertRaises(ValueError):
            simulate_daniell_cell("none", include_initial=1)

    def test_fluid_coupling_load_series_without_renderer(self):
        histories = {
            mode: simulate_fluid_coupling(mode, include_initial=True)["history"]
            for mode in ("empty", "filled", "locked", "magnetic")
        }
        chart = timeline_chart(histories, y="load", label="負荷", unit="パケット")
        self.assertEqual(chart["axes"]["x"]["unit"], "")
        by_name = {s["name"]: s["y"] for s in chart["series"]}
        self.assertEqual(by_name["empty"][-1], 0)
        self.assertEqual(by_name["filled"][-1], 40)
        self.assertEqual(by_name["locked"][-1], 80)
        self.assertEqual(by_name["magnetic"][-1], 20)
        self.assertTrue(all(y == 0 for y in by_name["empty"]))
        self.assertLess(by_name["filled"][5], by_name["locked"][5])

    def test_atom_fluid_shell_series_without_renderer(self):
        histories = {
            name: simulate_atom_fluid(name, include_initial=True)["history"]
            for name in ("protium", "deuterium", "tritium", "lithium-excited")
        }
        free = timeline_chart(
            {k: histories[k] for k in ("protium", "deuterium", "tritium")},
            y="free", label="自由電子", unit="パケット")
        by_free = {s["name"]: s["y"] for s in free["series"]}
        self.assertEqual(by_free["protium"], by_free["deuterium"])
        self.assertEqual(by_free["deuterium"], by_free["tritium"])
        self.assertEqual(by_free["protium"][0], 1)
        self.assertEqual(by_free["protium"][-1], 0)
        m_shell = timeline_chart(
            {"lithium-excited": histories["lithium-excited"]},
            y="M", label="M殻", unit="パケット")
        self.assertEqual(m_shell["series"][0]["y"][0], 2)
        self.assertEqual(m_shell["series"][0]["y"][-1], 0)

    def test_exchange_clearance_and_production_are_distinct(self):
        cases = {name: simulate_organ_network(
            duration_min=5, steps=500, sample_count=21, plasma_initial_amount=10,
            organs={"tissue": {"from_plasma_rate": 0.2, "clearance_rate": k}},
            plasma_clearance_rate=k, plasma_production_rate=p,
        )["samples"] for name, k, p in (("transfer", 0, 0), ("loss", .1, 0), ("gain", 0, 1))}
        opts = dict(x="time_min", x_unit="min", y=("plasma_amount", "tissue_amount"),
                    label="体内", unit="モデル量", decrease=True)
        chart = timeline_chart(cases, **opts, reference="transfer")
        self.assertEqual([s["name"] for s in chart["series"]], ["loss", "gain"])
        self.assertEqual(chart["axes"]["x"]["unit"], "min")
        for i, row in enumerate(cases["loss"]):
            t = i / 4
            self.assertEqual((row["step"], chart["series"][0]["x"][i]), (25 * i, t))
            loss = chart["series"][0]["y"][i]
            self.assertAlmostEqual(loss, -10 * math.expm1(-.1 * t), places=10)
            self.assertAlmostEqual(loss, row["cleared_amount"], places=10)
            self.assertAlmostEqual(chart["series"][1]["y"][i], -t, places=10)
        self.assertLess(cases["transfer"][-1]["plasma_amount"], 4)
        self.assertEqual(cases["transfer"][-1]["cleared_amount"], 0)
        for key in ("cleared", "plasma"):
            with self.assertRaises(ValueError):
                simulate_organ_network(organs={key: {}})

    def test_unregistered_tank_model_and_mismatched_starting_amounts(self):
        histories = {}
        for name, start in (("A", 12), ("B", 6)):
            net = Network(dt=1)
            net.tank("source", area=1, volume=start)
            net.tank("sink", area=1)
            net.pump("source", "sink", rate=2)
            result = net.run(6, sample_every=1, sample_amounts=True)
            self.assertEqual(result["conservation_error_q"], 0)
            histories[name] = [{"t": 0, "v:source": start}, *result["series"]]
        chart = timeline_chart(histories, x="t", y="v:source", label="在庫", unit="個",
                               decrease=True, reference="B")
        self.assertEqual(chart["series"][0]["y"], [0, 0, 0, 0, 2, 4, 6])

    def test_refuse_invalid_or_unpaired_observations(self):
        data = [{"step": 0, "n": 4}, {"step": 2, "n": 4}]
        opts = dict(y="n", label="N", unit="")
        for rows in ([], data[:1], data[::-1], data * 2, [data[0], {"step": 2}],
                     [data[0], {"step": 1, "n": 4}], [data[0], {"step": 2, "n": math.nan}],
                     [data[0], {"step": 2, "n": True}]):
            with self.assertRaises(ValueError):
                timeline_chart({"A": data, "B": rows}, **opts)
        for bad in ({"reference": "missing"}, {"y": ("n", "n")}, {"x": "n"}, {"decrease": 1}):
            with self.assertRaises(ValueError):
                timeline_chart({"A": data}, **(opts | bad))

    def test_terminal_preserves_every_observation_across_screen_boundaries(self):
        rows = [{"step": 3 * i, "n": 100 - i} for i in range(129)]
        views = timeline_views({"A": rows}, y="n", label="N", unit="個")
        self.assertEqual([len(s["frames"]) for s in views["terminal"]], [64, 64, 1])
        frames = [f for s in views["terminal"] for f in s["frames"]]
        self.assertEqual([f["label"] for f in frames], [f"計算ステップ {3 * i}" for i in range(129)])
        self.assertEqual([f["lines"] for f in frames],
                         [[f"A  {n} 個"] for n in views["chart"]["series"][0]["y"]])

    def test_rich_markdown_records_are_static_multi_series_and_terminals(self):
        rows = [{"step": i, "n": i} for i in range(65)]
        records = timeline_records({"A": rows}, y="n", label="N", unit="個")
        views = timeline_views({"A": rows}, y="n", label="N", unit="個")
        self.assertEqual(records[0], {"multi-series": views["chart"]})
        self.assertEqual(records[1:], [{"terminal": screen} for screen in views["terminal"]])
        self.assertEqual([set(item) for item in records],
                         [{"multi-series"}, {"terminal"}, {"terminal"}])
        self.assertNotIn("gif-series", {next(iter(item)) for item in records})

    def test_still_frames_replace_selection_animation_with_static_panels(self):
        rows = [{"step": i, "n": 10 - i} for i in range(9)]
        opts = dict(y="n", label="残量", unit="個")
        records = still_frames_records({"A": rows, "B": [{"step": i, "n": i} for i in range(9)]},
                                       **opts, count=3, tabs=True)
        panel = records[0]["frames"]
        self.assertEqual(list(records[0]), ["frames"])
        self.assertEqual(panel["tabs"], True)
        self.assertEqual(panel["numbered"], False)
        self.assertEqual([f["label"] for f in panel["frames"]], ["0", "4", "8"])
        self.assertEqual(panel["frames"][1]["terminal"]["frames"][0]["lines"],
                         ["A  6 個", "B  4 個"])
        guided = still_frames_records({"A": rows}, **opts, picks=(0, 8), guide=True)
        self.assertEqual(guided[0]["frames"]["guide"], True)
        self.assertEqual([f["label"] for f in guided[0]["frames"]["frames"]], ["0", "8"])
        checklist = still_frames_records({"A": rows}, **opts, picks=(0, 8), body="checklist",
                                         durations_ms=(250, 500))
        self.assertEqual([f["duration_ms"] for f in checklist[0]["frames"]["frames"]], [250, 500])
        self.assertEqual(checklist[0]["frames"]["frames"][0]["checklist"]["sections"][0]["items"],
                         [{"label": "A  10 個", "state": "info"}])
        for bad in (dict(count=1), dict(picks=(0,)), dict(picks=(0, 1), count=2),
                    dict(tabs=True, guide=True), dict(picks=(2, 1)), dict(picks=(0, 9)),
                    dict(picks=(0, 8), body="ui-mock"),
                    dict(picks=(0, 8), durations_ms=(1,)),
                    dict(picks=(0, 8), durations_ms=(1, 2**53 - 1)),
                    dict(picks=(0, 8), durations_ms=(0, 1))):
            with self.assertRaises(ValueError):
                still_frames_records({"A": rows}, **opts, **bad)

    def test_state_frames_keep_both_states_without_crossfade(self):
        states = {"開": {"水位": 4, "流量": 2}, "閉": {"水位": 4, "流量": 0}}
        records = state_frames_records(states, title="弁", unit="個", tabs=True)
        panel = records[0]["frames"]
        self.assertEqual(panel["tabs"], True)
        self.assertEqual([f["label"] for f in panel["frames"]], ["開", "閉"])
        self.assertEqual(panel["frames"][1]["checklist"]["sections"][0]["items"][1],
                         {"label": "流量  0 個", "state": "info"})
        terminal = state_frames_records(states, title="弁", unit="個", body="terminal", guide=True)
        self.assertEqual(terminal[0]["frames"]["guide"], True)
        self.assertEqual(terminal[0]["frames"]["frames"][0]["terminal"]["frames"][0]["lines"],
                         ["水位  4 個", "流量  2 個"])
        for bad in ({"開": states["開"]}, {"開": {}, "閉": states["閉"]},
                    {"開": states["開"], "閉": {"水位": 1}},
                    {"開": states["開"], "閉": {"水位": float("nan"), "流量": 0}}):
            with self.assertRaises(ValueError):
                state_frames_records(bad, title="弁", unit="個")

    def test_bento_records_are_static_multi_card_snapshots(self):
        cases = {
            "A": [{"step": i, "n": 10 - i, "m": i} for i in range(5)],
            "B": [{"step": i, "n": i, "m": 2 * i} for i in range(5)],
        }
        panels = (
            {"id": "level", "y": "n", "label": "残量", "unit": "個", "tone": "accent"},
            {"id": "moved", "y": "m", "label": "移動量", "unit": "個", "col_span": 1},
        )
        records = bento_records(cases, title="同一時点", panels=panels, columns=2, pick=2, narrow=1)
        board = records[0]["bento"]
        self.assertEqual(list(records[0]), ["bento"])
        self.assertEqual(board["columns"], 2)
        self.assertEqual(board["narrow"], {"columns": 1})
        self.assertEqual([c["id"] for c in board["cards"]], ["level", "moved"])
        self.assertEqual(board["cards"][0]["tone"], "accent")
        self.assertEqual(board["cards"][0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "A  8 個", "state": "info"}, {"label": "B  2 個", "state": "info"}])
        self.assertEqual(board["cards"][1]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "A  2 個", "state": "info"}, {"label": "B  4 個", "state": "info"}])
        default_pick = bento_records(cases, title="末尾", panels=panels[:1])
        self.assertEqual(default_pick[0]["bento"]["cards"][0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "A  6 個", "state": "info"}, {"label": "B  4 個", "state": "info"}])
        for bad in (
            dict(panels=[]),
            dict(panels=[{"id": "x", "y": "n", "label": "残量"}]),
            dict(panels=[{"id": "x", "y": "n", "label": "残量", "unit": "個"},
                         {"id": "x", "y": "m", "label": "移動量", "unit": "個"}]),
            dict(panels=panels, pick=9),
            dict(panels=panels, columns=0),
            dict(panels=panels, narrow=3),
            dict(panels=[{"id": "x", "y": "n", "label": "残量", "unit": "個", "extra": 1}]),
        ):
            with self.assertRaises(ValueError):
                bento_records(cases, title="同一時点", **bad)

    def test_transition_area_pairs_timeline_and_gif_timed_frames(self):
        rows = [{"step": i, "n": 10 - i} for i in range(9)]
        opts = dict(y="n", label="残量", unit="個")
        records = transition_area_records({"A": rows}, **opts, picks=(0, 4, 8), delay_ms=180)
        self.assertEqual([set(item) for item in records], [{"multi-series"}, {"frames"}])
        self.assertEqual(records[0]["multi-series"], timeline_chart({"A": rows}, **opts))
        panel = records[1]["frames"]
        self.assertEqual(panel["guide"], True)
        self.assertEqual([f["label"] for f in panel["frames"]], ["0", "4", "8"])
        self.assertEqual([f["duration_ms"] for f in panel["frames"]], [180, 180, 180])
        self.assertEqual(panel["frames"][1]["terminal"]["frames"][0]["lines"], ["A  6 個"])
        tabs = transition_area_records({"A": rows}, **opts, count=2, delay_ms=90,
                                       tabs=True, guide=False, body="checklist")
        self.assertEqual(tabs[1]["frames"]["tabs"], True)
        self.assertEqual([f["duration_ms"] for f in tabs[1]["frames"]["frames"]], [90, 90])
        for bad in (dict(picks=(0, 4), tabs=True, guide=True),
                    dict(picks=(0, 4), tabs=False, guide=False),
                    dict(picks=(0, 4), delay_ms=0),
                    dict(picks=(0,))):
            with self.assertRaises(ValueError):
                transition_area_records({"A": rows}, **opts, **bad)

    def test_state_transition_area_keeps_one_viewport_with_gif_delay(self):
        states = {"開": {"水位": 4, "流量": 2}, "閉": {"水位": 4, "流量": 0}}
        records = state_transition_area_records(states, title="弁", unit="個", delay_ms=180)
        self.assertEqual(list(records[0]), ["frames"])
        panel = records[0]["frames"]
        self.assertEqual(panel["guide"], True)
        self.assertEqual([f["label"] for f in panel["frames"]], ["開", "閉"])
        self.assertEqual([f["duration_ms"] for f in panel["frames"]], [180, 180])
        tabs = state_transition_area_records(states, title="弁", unit="個", delay_ms=50,
                                             tabs=True, guide=False)
        self.assertEqual(tabs[0]["frames"]["tabs"], True)
        self.assertEqual([f["duration_ms"] for f in tabs[0]["frames"]["frames"]], [50, 50])
        for bad in (dict(tabs=True, guide=True), dict(tabs=False, guide=False),
                    dict(delay_ms=0)):
            with self.assertRaises(ValueError):
                state_transition_area_records(states, title="弁", unit="個", **bad)

    def test_shared_address_keeps_ranks_without_sync_highlight(self):
        matrix = ((1, -2, 3, 4), (5, 6, -7, 8), (9, 10, 11, -12))
        cube = tuple(
            tuple(tuple(100 * i + 10 * j + k for k in (1, 2)) for j in (1, 2, 3, 4))
            for i in (1, 2, 3))
        hyper = tuple(
            tuple(
                tuple(tuple(1000 * i + 100 * j + 10 * k + l for l in (1, 2, 3))
                      for k in (1, 2))
                for j in (1, 2, 3, 4))
            for i in (1, 2, 3))
        ranks = {
            "a": {"indices": (), "values": 7},
            "v_i": {"indices": ("i",), "values": (3, 4, -1)},
            "M_ij": {"indices": ("i", "j"), "values": matrix},
            "A_ijk": {"indices": ("i", "j", "k"), "values": cube},
            "B_ijkl": {"indices": ("i", "j", "k", "l"), "values": hyper},
        }
        addresses = {
            "共有1": {"i": 2, "j": 3, "k": 1, "l": 1},
            "lだけ": {"i": 2, "j": 3, "k": 1, "l": 2},
        }
        records = shared_address_records(
            ranks, title="一つの住所", addresses=addresses, unit="量", guide=True)
        panel = records[0]["frames"]
        self.assertEqual(panel["guide"], True)
        self.assertEqual([f["label"] for f in panel["frames"]], ["共有1", "lだけ"])
        first = [item["label"] for item in panel["frames"][0]["checklist"]["sections"][0]["items"]]
        second = [item["label"] for item in panel["frames"][1]["checklist"]["sections"][0]["items"]]
        self.assertEqual(first[:4], ["i  2", "j  3", "k  1", "l  1"])
        self.assertEqual(second[:4], ["i  2", "j  3", "k  1", "l  2"])
        self.assertEqual(first[4:],
                         ["a  7 量", "v_i  4 量", "M_ij  -7 量", "A_ijk  231 量", "B_ijkl  2311 量"])
        self.assertEqual(second[4:],
                         ["a  7 量", "v_i  4 量", "M_ij  -7 量", "A_ijk  231 量", "B_ijkl  2312 量"])
        # Only l and the 4-tensor change; lower ranks ignore l.
        self.assertEqual([line for line in first if not line.startswith(("l  ", "B_ijkl "))],
                         [line for line in second if not line.startswith(("l  ", "B_ijkl "))])
        board = shared_address_bento_records(
            ranks, title="共有1の各 rank", address=addresses["共有1"], unit="量",
            columns=2, narrow=1)
        cards = board[0]["bento"]["cards"]
        self.assertEqual([c["id"] for c in cards], list(ranks))
        self.assertEqual(board[0]["bento"]["columns"], 2)
        self.assertEqual(cards[0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "選択  7 量", "state": "info"},
                          {"label": "成分数  1", "state": "info"}])
        self.assertEqual(cards[2]["body"]["checklist"]["sections"][0]["heading"],
                         "M_ij(i=2 j=3)")
        self.assertEqual(cards[-1]["body"]["checklist"]["sections"][0]["items"][1],
                         {"label": "成分数  72", "state": "info"})
        for bad in (
            dict(ranks={}, addresses=addresses),
            dict(ranks=ranks, addresses={"だけ": addresses["共有1"]}),
            dict(ranks=ranks, addresses={"a": {"i": 1, "j": 1, "k": 1, "l": 1},
                                         "b": {"i": 1, "j": 1, "k": 1}}),
            dict(ranks={"i": {"indices": (), "values": 1}},
                 addresses={"a": {"i": 1}, "b": {"i": 1}}),
            dict(ranks=ranks, addresses={"a": {"i": 0, "j": 1, "k": 1, "l": 1},
                                         "b": {"i": 1, "j": 1, "k": 1, "l": 1}}),
            dict(ranks={**ranks, "v_i": {"indices": ("i",), "values": (1, 2)}},
                 addresses={"a": {"i": 1, "j": 1, "k": 1, "l": 1},
                            "b": {"i": 3, "j": 1, "k": 1, "l": 1}}),
            dict(ranks={**ranks, "v_i": {"indices": ("i", "z"), "values": matrix}},
                 addresses=addresses),
        ):
            with self.assertRaises(ValueError):
                shared_address_records(title="一つの住所", **bad)
        with self.assertRaises(ValueError):
            shared_address_bento_records(ranks, title="x", address={"i": 9, "j": 1, "k": 1, "l": 1})

    def test_layout_compare_keeps_column_and_list_without_morph(self):
        cases = {
            "A": [{"step": i, "n": 10 - i, "m": i} for i in range(5)],
            "B": [{"step": i, "n": i, "m": 2 * i} for i in range(5)],
        }
        panels = (
            {"id": "level", "y": "n", "label": "残量", "unit": "個"},
            {"id": "moved", "y": "m", "label": "移動量", "unit": "個"},
        )
        records = layout_compare_records(
            cases, title="同一時点", panels=panels, pick=2, narrow=1)
        self.assertEqual([set(item) for item in records], [{"bento"}, {"bento"}])
        column, listed = (item["bento"] for item in records)
        self.assertEqual(column["title"], "同一時点（カラム）")
        self.assertEqual(listed["title"], "同一時点（リスト）")
        self.assertEqual(column["columns"], 2)
        self.assertEqual(listed["columns"], 1)
        self.assertEqual(column["narrow"], {"columns": 1})
        self.assertNotIn("narrow", listed)
        self.assertEqual([c["id"] for c in column["cards"]], ["level", "moved"])
        self.assertEqual(column["cards"][0]["body"], listed["cards"][0]["body"])
        named = layout_compare_records(
            cases, title="板", panels=panels[:1], column_label="格子", list_label="縦並び")
        self.assertEqual(named[0]["bento"]["title"], "板（格子）")
        self.assertEqual(named[1]["bento"]["title"], "板（縦並び）")
        self.assertEqual(named[0]["bento"]["columns"], 1)
        for bad in (
            dict(panels=[]),
            dict(panels=panels, column_label=""),
            dict(panels=panels, list_label=" "),
            dict(panels=panels, column_columns=0),
        ):
            with self.assertRaises(ValueError):
                layout_compare_records(cases, title="同一時点", **bad)

    def test_guide_views_share_chart_table_and_still_chrome(self):
        rows = [{"step": i, "n": 10 - i} for i in range(9)]
        views = guide_views({"A": rows}, y="n", label="残量", unit="個", picks=(0, 4, 8))
        self.assertEqual(views["total"], 9)
        self.assertEqual(views["frames"]["frames"]["guide"], True)
        self.assertEqual([f["label"] for f in views["frames"]["frames"]["frames"]],
                         ["0", "4", "8"])
        self.assertEqual(views["rows"], [(0, 10), (4, 6), (8, 2)])
        self.assertEqual(len(views["chart"]["series"][0]["x"]), 9)
        tabs = guide_views({"A": rows}, y="n", label="残量", unit="個", picks=(0, 8), tabs=True)
        self.assertEqual(tabs["frames"]["frames"]["tabs"], True)
        self.assertNotIn("guide", tabs["frames"]["frames"])
        with self.assertRaises(ValueError):
            guide_views({"A": rows}, y="n", label="残量", unit="個", picks=(0, 8),
                        tabs=True, guide=True)

    def test_compare_records_keep_both_sides_without_swipe(self):
        records = compare_records(
            title="開閉",
            unit="個",
            left={"label": "開", "metrics": {"水位": 4, "流量": 2}, "tone": "success",
                  "verdict": "流れる"},
            right={"label": "閉", "metrics": {"水位": 4, "流量": 0}, "tone": "danger",
                   "verdict": "止まる"},
            caption="両状態を残す",
        )
        panel = records[0]["compare"]
        self.assertEqual(list(records[0]), ["compare"])
        self.assertEqual(panel["title"], "開閉")
        self.assertEqual(panel["caption"], "両状態を残す")
        self.assertEqual([side["label"] for side in panel["sides"]], ["開", "閉"])
        self.assertEqual(panel["sides"][0]["tone"], "success")
        self.assertEqual(panel["sides"][1]["verdict"], "止まる")
        self.assertEqual(panel["sides"][0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "水位  4 個", "state": "info"},
                          {"label": "流量  2 個", "state": "info"}])
        cases = {
            "A": [{"step": i, "n": 10 - i} for i in range(5)],
            "B": [{"step": i, "n": i} for i in range(5)],
        }
        observed = case_compare_records(
            cases, title="末尾", left="A", right="B", y="n", label="残量", unit="個",
            left_tone="warning", right_verdict="増えた")
        sides = observed[0]["compare"]["sides"]
        self.assertEqual(sides[0]["label"], "A")
        self.assertEqual(sides[0]["tone"], "warning")
        self.assertEqual(sides[0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "残量  6 個", "state": "info"}])
        self.assertEqual(sides[1]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "残量  4 個", "state": "info"}])
        self.assertEqual(sides[1]["verdict"], "増えた")
        mid = case_compare_records(
            cases, title="中間", left="A", right="B", pick=2, y="n", label="残量", unit="個")
        self.assertEqual(mid[0]["compare"]["sides"][0]["body"]["checklist"]["sections"][0]["items"],
                         [{"label": "残量  8 個", "state": "info"}])
        for bad in (
            dict(title="", left={"label": "A", "metrics": {"n": 1}},
                 right={"label": "B", "metrics": {"n": 2}}),
            dict(title="対比", left={"label": "A", "metrics": {}},
                 right={"label": "B", "metrics": {"n": 2}}),
            dict(title="対比", left={"label": "A", "metrics": {"n": 1}, "tone": "pink"},
                 right={"label": "B", "metrics": {"n": 2}}),
            dict(title="対比", left={"label": "A", "metrics": {"n": 1}, "verdict": ""},
                 right={"label": "B", "metrics": {"n": 2}}),
            dict(title="対比", left={"label": "A", "metrics": {"n": 1}, "extra": 1},
                 right={"label": "B", "metrics": {"n": 2}}),
        ):
            with self.assertRaises(ValueError):
                compare_records(**bad)
        for bad in (
            dict(left="missing", right="B"),
            dict(left="A", right="A"),
            dict(left="A", right="B", pick=9),
            dict(left="A", right="B", left_tone="pink"),
        ):
            with self.assertRaises(ValueError):
                case_compare_records(cases, title="末尾", y="n", label="残量", unit="個", **bad)

    def test_card_board_keeps_legend_groups_and_badges_without_tween(self):
        cards = (
            {"id": "open", "title": "開", "badge": "流れる", "lines": ["流量 2", {"text": "水位は保つ", "tone": "tip"}]},
            {"id": "shut", "title": "閉", "badge": "止まる", "badge_tone": "danger",
             "lines": ["流量 0", "水位は保つ"]},
            {"id": "half", "title": "半開", "lines": ["流量 1"]},
        )
        legend = (
            {"key": "flow", "label": "流れる", "tone": "success", "mark": "→"},
            {"key": "stop", "label": "止まる", "tone": "danger", "mark": "■"},
        )
        groups = (
            {"label": "端点", "ids": ("open", "shut")},
            {"label": "中間", "ids": ("half",)},
        )
        records = card_board_records(
            title="弁の目録", cards=cards, legend=legend, groups=groups,
            columns=3, numbered=True, caption="静止ポスター")
        board = records[0]["card-board"]
        self.assertEqual(list(records[0]), ["card-board"])
        self.assertEqual(board["numbered"], True)
        self.assertEqual(board["layout"], "grid")
        self.assertEqual(board["columns"], 3)
        self.assertEqual([card["id"] for card in board["cards"]], ["open", "shut", "half"])
        self.assertEqual(board["cards"][0]["badge"], "流れる")
        self.assertEqual(board["cards"][0]["lines"][1], {"text": "水位は保つ", "tone": "tip"})
        self.assertEqual(board["cards"][1]["badge_tone"], "danger")
        self.assertEqual(board["legend"][0]["mark"], "→")
        self.assertEqual(board["groups"][0]["ids"], ["open", "shut"])
        layouts = card_board_layout_compare_records(
            title="弁の目録", cards=cards[:2], legend=legend[:1])
        self.assertEqual([set(item) for item in layouts], [{"card-board"}, {"card-board"}])
        self.assertEqual(layouts[0]["card-board"]["layout"], "grid")
        self.assertEqual(layouts[1]["card-board"]["layout"], "rows")
        self.assertNotIn("columns", layouts[1]["card-board"])
        cases = {
            "A": [{"step": i, "n": 10 - i} for i in range(5)],
            "B": [{"step": i, "n": i} for i in range(5)],
        }
        observed = case_card_board_records(
            cases, title="残量板", y="n", label="残量", unit="個", pick=2,
            badge="中間", numbered=True)
        panel = observed[0]["card-board"]
        self.assertEqual([card["id"] for card in panel["cards"]], ["A", "B"])
        self.assertEqual(panel["cards"][0]["lines"][0]["text"], "残量（個）  8 個")
        self.assertEqual(panel["cards"][0]["badge"], "中間")
        split = card_board_group_records(
            title="弁の目録", cards=cards, groups=groups, legend=legend, columns=2)
        self.assertEqual(len(split), 2)
        self.assertEqual(split[0]["card-board"]["title"], "弁の目録 — 端点")
        self.assertEqual([card["id"] for card in split[0]["card-board"]["cards"]],
                         ["open", "shut"])
        self.assertEqual([card["id"] for card in split[1]["card-board"]["cards"]], ["half"])
        self.assertEqual(split[0]["card-board"]["legend"], board["legend"])
        for bad in (
            dict(title="", cards=cards[:1]),
            dict(title="板", cards=[]),
            dict(title="板", cards=[{"id": "a", "title": "A"}]),
            dict(title="板", cards=[{"id": "a", "title": "A", "lines": []}],
            ),
            dict(title="板", cards=cards[:1], columns=5),
            dict(title="板", cards=cards[:1], layout="rows", columns=2),
            dict(title="板", cards=cards[:2],
                 groups=({"label": "x", "ids": ("open",)},)),
            dict(title="板", cards=cards[:1],
                 legend=({"key": "a", "label": "A", "tone": "pink", "mark": "·"},)),
            dict(title="板", cards=[{"id": "a", "title": "A", "lines": ["x"],
                                     "href": "http://example.com"}]),
        ):
            with self.assertRaises(ValueError):
                card_board_records(**bad)
        with self.assertRaises(ValueError):
            case_card_board_records(cases, title="残量板", y="n", label="残量", unit="個", pick=9)

    def test_template_doc_main_modes(self):
        import contextlib, io, tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmp:
            doc = Path(tmp) / "doc.md"
            # --init creates doc and runs update_doc=None fallback
            rc = template_doc_main(doc, lambda: "BASE\n", lambda: "RICH\n", "desc", argv=["--init"])
            self.assertEqual(rc, 0)
            self.assertEqual(doc.read_text(encoding="utf-8"), "BASE\n")

            # default run updates existing doc using update_doc
            rc = template_doc_main(doc, lambda: "BASE\n", lambda: "RICH\n", "desc",
                                   update_doc=lambda s: s + "UPDATED\n", argv=[])
            self.assertEqual(rc, 0)
            self.assertEqual(doc.read_text(encoding="utf-8"), "BASE\nUPDATED\n")

            # --rich-markdown prints build_rich() without rewriting doc
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = template_doc_main(doc, lambda: "NEW\n", lambda: "RICH:TOON(7)\n", "desc",
                                       argv=["--rich-markdown"])
            self.assertEqual(rc, 0)
            self.assertEqual(buf.getvalue(), "RICH:TOON(7)\n")
            self.assertEqual(doc.read_text(encoding="utf-8"), "BASE\nUPDATED\n")

            # --init and --rich-markdown are mutually exclusive
            err = io.StringIO()
            with contextlib.redirect_stderr(err), self.assertRaises(SystemExit) as ctx:
                template_doc_main(doc, lambda: "BASE\n", lambda: "RICH\n", "desc",
                                  argv=["--init", "--rich-markdown"])
            self.assertEqual(ctx.exception.code, 2)

