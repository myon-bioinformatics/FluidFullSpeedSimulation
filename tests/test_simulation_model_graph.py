"""Every simulation has a model graph whose edges stay on named parts."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib.simulation_model_graph import covered_modules, models


ROOT = Path(__file__).resolve().parents[1]


class SimulationModelGraphTests(unittest.TestCase):
    def test_every_simulation_module_has_a_model_graph(self) -> None:
        modules = {
            path.stem
            for path in (ROOT / "fluidlib").glob("*_sim.py")
            if path.stem != "centrality_spine_sim"
        }
        self.assertEqual(modules, set(covered_modules()))
        rows = models()
        self.assertEqual(len(rows), len({row["name"] for row in rows}))
        self.assertGreaterEqual(len(rows), len(modules))
        for row in rows:
            nodes = set(row["nodes"])
            self.assertEqual(len(nodes), len(row["nodes"]), row["name"])
            self.assertTrue(nodes, row["name"])
            for left, right in row["edges"]:
                self.assertIn(left, nodes, row["name"])
                self.assertIn(right, nodes, row["name"])


if __name__ == "__main__":
    unittest.main()
