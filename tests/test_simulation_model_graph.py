"""Every simulation has a model graph whose edges stay on named parts."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib.centrality_spine_sim import cases
from fluidlib.simulation_model_graph import CASE_MODULES, covered_modules, models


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

    def test_magsafe_graph_follows_coupled_state_and_energy_dependencies(self) -> None:
        graph, = [row for row in models() if row["module"] == "magsafe_sim"]
        self.assertEqual(graph["nodes"], ("x", "y", "vx", "vy", "theta", "omega", "w_damp"))
        incoming = {node: {left for left, right in graph["edges"] if right == node} for node in graph["nodes"]}
        self.assertEqual(incoming, {
            "x": {"vx"}, "y": {"vy"}, "theta": {"omega"},
            "vx": {"x", "y", "theta", "vx"}, "vy": {"x", "y", "theta", "vy"},
            "omega": {"x", "y", "theta", "omega"}, "w_damp": {"vx", "vy", "omega"},
        })

    def test_ultracentrifuge_uses_the_state_equation_graph_only(self) -> None:
        rows = models()
        names = {row["name"] for row in rows}
        self.assertNotIn("ffss-ultracentrifuge", names)
        centrifuge = next(row for row in rows if row["name"] == "ffss-centrifuge")
        self.assertEqual(centrifuge["module"], "ultracentrifuge_sim")
        self.assertEqual(centrifuge["nodes"], ("radius",))
        self.assertEqual(centrifuge["edges"], (("radius", "radius"),))
        claimed = [module for row in rows for module in ([row["module"]] if row["module"] != "ffss" else [])]
        self.assertEqual(claimed.count("ultracentrifuge_sim"), 1)
        self.assertEqual(CASE_MODULES["ultracentrifuge_sim"], ("ffss-centrifuge",))
        leftover = [row["name"] for row in rows if row["module"] == "ultracentrifuge_sim"]
        self.assertEqual(leftover, ["ffss-centrifuge"])

    def test_state_equation_model_graphs_keep_directed_ode_edges(self) -> None:
        catalog = {case["name"]: case for case in cases()}
        rows = {row["name"]: row for row in models()}
        charged = rows["ffss-charged-particle"]
        self.assertEqual(charged["nodes"], catalog["ffss-charged-particle"]["nodes"])
        self.assertEqual(
            charged["edges"],
            (("vx", "x"), ("vy", "y"), ("vy", "vx"), ("vx", "vy"), ("vy", "e_work")),
        )
        self.assertNotIn(("vy", "vz"), charged["edges"])
        disk = rows["ffss-disk-bowl"]
        self.assertEqual(
            disk["edges"],
            (
                ("xd", "x"), ("pd", "phi"), ("x", "xd"), ("phi", "xd"),
                ("pd", "xd"), ("x", "pd"), ("phi", "pd"), ("pd", "pd"),
            ),
        )
        self.assertNotIn(("xd", "pd"), disk["edges"])
        self.assertNotIn("ffss-piston", rows)
        self.assertEqual(rows["ffss-adiabatic-piston"]["module"], "adiabatic_piston_sim")


if __name__ == "__main__":
    unittest.main()
