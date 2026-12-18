"""Check the same records used by the rich Markdown host without a renderer."""
import json
import unittest
from unittest.mock import patch

import ffss as ff
from fluidlib import timeline
from fluidlib.experiment_observations import MEASUREMENTS, observations
from fluidlib.simulation_inputs import sample_indices
from scripts.experiment_guides import EXHIBITS, exhibit, experiment_graph, guide


def figures(source):
    return [json.loads(part.split("```")[0]) for part in source.split("```toon\n")[1:]]


class ExperimentGuideTests(unittest.TestCase):
    def test_experiment_graph_keeps_conditions_distinct(self):
        for key, (quantity, unit, sources) in MEASUREMENTS.items():
            graph = experiment_graph([key])
            labels = graph["node_labels"]
            self.assertEqual(graph["nodes"], list(labels))
            self.assertEqual(graph["edges"][0], ["root", key])
            self.assertIn(quantity, labels[key])
            self.assertIn(unit, labels[key])
            self.assertEqual([(parent, labels[child]) for parent, child in graph["edges"][1:]],
                             [(key, source[0]) for source in sources])
        for keys in ([], ["E01", "E01"], ["unknown"]):
            with self.assertRaises(ValueError):
                experiment_graph(keys)

    def test_catalog_and_summary_experiments(self):
        self.assertEqual(set(EXHIBITS), set(ff.EXPERIMENTS))
        self.assertEqual(set(MEASUREMENTS), set(EXHIBITS))
        for key, x, y in [("E14", "q", "caught"), ("E17", "scale", "travel")]:
            rows = [{x: v, y: v + 1, "missed": 29 - v} for v in (1, 2, 8)]
            chart, frames = figures(exhibit(key, {"summary": rows}, toon=json))
            self.assertEqual(chart["multi-series"]["series"][0]["x"], [1, 2, 8])
            self.assertEqual(len(frames["frames"]["frames"]), 3)

    def test_actual_cell_and_paired_flow(self):
        doc = guide(["E34", "E33"], toon=json)
        self.assertNotIn(".gif", doc)
        cell, steps, flow, _ = figures(doc)
        self.assertIn("| 20 | 0 | 2 | 80 |", doc)
        self.assertEqual([s["y"][-1] for s in cell["multi-series"]["series"]], [0, 2, 80])
        self.assertEqual([f["label"] for f in steps["frames"]["frames"]], ["1", "2", "10", "20"])
        a, b = flow["multi-series"]["series"]
        self.assertEqual(a["x"][-1], 1440)
        self.assertAlmostEqual(b["y"][-1] - a["y"][-1], 504)

    def test_atom_fluid_keeps_still_inventory_and_lesson(self):
        doc = guide(["E37"], toon=json)
        self.assertNotIn(".gif", doc)
        chart, steps, isotopes, lesson = figures(doc)
        self.assertEqual([s["y"][-1] for s in chart["multi-series"]["series"]], [0, 0, 0, 0])
        self.assertEqual([f["label"] for f in steps["frames"]["frames"]], ["1", "2", "3", "5", "20"])
        self.assertIn("frames", isotopes)
        self.assertIn("frames", lesson)
        self.assertEqual(len(isotopes["frames"]["frames"]), 3)
        self.assertEqual(len(lesson["frames"]["frames"]), 5)

    def test_bernoulli_bodies_keeps_still_board_and_compare(self):
        doc = guide(["E38"], toon=json)
        self.assertNotIn(".gif", doc)
        self.assertIn("card-board", doc)
        self.assertIn("compare", doc)
        self.assertIn("frames", doc)
        chart, *rest = figures(doc)
        self.assertEqual(len(chart["multi-series"]["series"]), 3)
        self.assertTrue(any("card-board" in block for block in rest)
                        or "card-board" in doc)

    def test_bernoulli_gripper_keeps_still_board_and_compare(self):
        doc = guide(["E39"], toon=json)
        self.assertNotIn(".gif", doc)
        self.assertIn("card-board", doc)
        self.assertIn("compare", doc)
        self.assertIn("frames", doc)
        chart, *rest = figures(doc)
        self.assertEqual(len(chart["multi-series"]["series"]), 1)
        self.assertTrue(any("card-board" in block for block in rest)
                        or "card-board" in doc)

    def test_preserve_transition_neighbors_even_when_thinning(self):
        cases = {"clog": [{"t": i + 1, "h:take/1": [0] * 9 + [i]} for i in range(310)]}
        chart, frames = figures(exhibit("E13", cases, toon=json))
        series = chart["multi-series"]["series"][0]
        self.assertEqual(series["mode"], "markers")
        self.assertLess(len(series["x"]), 310)
        self.assertEqual(series["y"], [t - 1 for t in series["x"]])
        for f in frames["frames"]["frames"]:
            self.assertIn(int(f["label"].split()[0]), series["x"])
        self.assertTrue({182, 183, 267, 268}.issubset(series["x"]))

    def test_reject_missing_nonfinite_and_repeated_times(self):
        for bad in ({"t": 2}, {"t": 2, "h:tank": float("nan")}, {"t": 1, "h:tank": 4}):
            with self.assertRaises((KeyError, ValueError)):
                exhibit("E01", {"fill": [{"t": 1, "h:tank": 3}, bad]}, toon=json)
        runs = observations("E34")
        runs["porous"].pop()
        with self.assertRaises(ValueError):
            exhibit("E34", runs, toon=json)

    def test_reproduction_command_wraps_only_between_ids(self):
        from shlex import split

        keys = list(EXHIBITS)[:9]
        with patch("scripts.experiment_guides.exhibit", return_value="sample"):
            source = guide(keys, toon=json, read=lambda key: {})
        shell = source.split("```sh\n")[1].split("```")[0]
        self.assertLessEqual(max(map(len, shell.splitlines())), 38)
        self.assertEqual(split(shell.replace("\\\n", " ").split("python -m ")[1]),
                         ["scripts.experiment_guides", *keys, ">", "guide.md"])

    def test_section_counts_do_not_depend_on_rendered_characters(self):
        runs = observations("E09")
        rows = runs["section:water"]
        expected = [0, 60, 120, 159, 160, 160]
        self.assertEqual([row["fill_cells"] for row in rows], expected)
        for row in rows:
            del row["lines"]
        chart, _ = figures(exhibit("E09", runs, toon=json))
        self.assertEqual(chart["multi-series"]["series"][0]["y"], expected)

    def test_single_projection_and_distinct_rounding_rules(self):
        runs = observations("E34")
        with patch.object(timeline, "timeline_chart", wraps=timeline.timeline_chart) as project:
            exhibit("E34", runs, toon=json)
            project.assert_called_once()
        self.assertEqual(sample_indices(5, 3), {0, 2, 5})
        cases = {"sample": [{"step": i, "v": i} for i in range(6)]}
        frames = timeline.still_frames_records(cases, y="v", label="v", unit="", count=3, guide=True)
        self.assertEqual([f["label"] for f in frames[0]["frames"]["frames"]], ["0", "3", "5"])
