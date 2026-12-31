"""Unit tests for fluidlib.periodic_shell_sim and fluidlib.symmetry_walk_sim."""

from __future__ import annotations

import unittest

from fluidlib.periodic_shell_sim import simulate_periodic_filling
from fluidlib.symmetry_walk_sim import simulate_symmetry_walk


class PeriodicShellSimTests(unittest.TestCase):
    def test_full_periodic_table_pauli_and_blocks(self) -> None:
        res = simulate_periodic_filling(max_atomic_number=118, sample_count=20)
        self.assertEqual(res["electron_count"], 118)
        self.assertEqual(res["pauli_violations"], 0)
        self.assertEqual(res["noble_gas_closures"], [2, 10, 18, 36, 54, 86, 118])
        # s: 8*2=16, p: 6*6=36, d: 4*10=40, f: 2*14=28 ->Wait: 8s is unfilled; Z=118 has 7s, 6p, 4d, 2f ->Wait: 7s=14, 6p=36, 4d=40, 2f=28 = 118!
        self.assertEqual(res["block_totals"], {"s": 14, "p": 36, "d": 40, "f": 28})
        self.assertTrue(res["observations"])

    def test_invalid_max_atomic_number(self) -> None:
        for bad in (0, 119, True, "10"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                simulate_periodic_filling(bad)  # type: ignore[arg-type]


class SymmetryWalkSimTests(unittest.TestCase):
    def test_adjacent_transpositions_mix_to_uniform_s4(self) -> None:
        res = simulate_symmetry_walk(degree=4, steps=80, generator_set="adjacent_transpositions", lazy_prob=0.5)
        self.assertEqual(res["group_order"], 24)
        self.assertLess(res["max_prob_error"], 1e-12)
        self.assertLess(res["final_tv_distance"], 0.05)
        self.assertAlmostEqual(res["final_even_mass"], 0.5, delta=0.05)
        self.assertEqual(res["support_size"], 24)

    def test_three_cycles_stay_trapped_in_a4(self) -> None:
        res = simulate_symmetry_walk(degree=4, steps=60, generator_set="three_cycles", lazy_prob=0.5)
        self.assertLess(res["max_prob_error"], 1e-12)
        self.assertAlmostEqual(res["final_even_mass"], 1.0, places=12)
        self.assertEqual(res["final_odd_mass"], 0.0)
        self.assertAlmostEqual(res["final_tv_distance"], 0.5, delta=1e-3)
        self.assertEqual(res["support_size"], 12)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_symmetry_walk(degree=1)
        with self.assertRaises(ValueError):
            simulate_symmetry_walk(degree=6)
        with self.assertRaises(ValueError):
            simulate_symmetry_walk(degree=2, generator_set="three_cycles")
        with self.assertRaises(ValueError):
            simulate_symmetry_walk(lazy_prob=1.0)
        with self.assertRaises(ValueError):
            simulate_symmetry_walk(generator_set="unknown")


class SimulationGraphRegistrationTests(unittest.TestCase):
    def test_two_discrete_models_have_matching_graphs(self) -> None:
        from fluidlib.simulation_model_graph import _new_graphs, covered_modules

        wanted = {"periodic_shell_sim", "symmetry_walk_sim"}
        self.assertTrue(wanted.issubset(covered_modules()))
        rows = [r for r in _new_graphs() if r["module"] in wanted]
        self.assertEqual(len(rows), 2)
        by_module = {r["module"]: r for r in rows}
        self.assertEqual(set(by_module), wanted)
        for row in rows:
            nodes = set(row["nodes"])
            self.assertEqual(len(nodes), len(row["nodes"]))
            self.assertTrue(all(a in nodes and b in nodes for a, b in row["edges"]))
            self.assertEqual(row["source"], "simulation")
        shell = set(by_module["periodic_shell_sim"]["edges"])
        self.assertIn(("madelung-slots", "microstate"), shell)
        self.assertIn(("occupied", "pauli-violations"), shell)
        self.assertIn(("subshell-counts", "unpaired-electrons"), shell)
        walk = set(by_module["symmetry_walk_sim"]["edges"])
        self.assertIn(("transition-table", "probabilities"), walk)
        self.assertIn(("probabilities", "probabilities"), walk)
        self.assertIn(("parity-mask", "even-mass"), walk)
        self.assertIn(("uniform", "total-variation"), walk)


if __name__ == "__main__":
    unittest.main()
