"""Check the same records used by the rich Markdown host without a renderer."""
import json
import unittest

import fluidfullspeedsimulation as ff
from scripts.experiment_guides import EXHIBITS, exhibit, guide, observations


def figures(source):
    return [json.loads(part.split("```")[0]) for part in source.split("```toon\n")[1:]]


class ExperimentGuideTests(unittest.TestCase):
    def test_catalog_and_summary_experiments(self):
        self.assertEqual(set(EXHIBITS), set(ff.EXPERIMENTS))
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
        from unittest.mock import patch

        keys = list(EXHIBITS)[:9]
        with patch("scripts.experiment_guides.exhibit", return_value="sample"):
            source = guide(keys, toon=json, read=lambda key: {})
        shell = source.split("```sh\n")[1].split("```")[0]
        self.assertLessEqual(max(map(len, shell.splitlines())), 38)
        self.assertEqual(split(shell.replace("\\\n", " ").split("python -m ")[1]),
                         ["scripts.experiment_guides", *keys, ">", "guide.md"])
