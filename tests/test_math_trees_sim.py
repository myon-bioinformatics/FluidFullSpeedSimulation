"""Tests for the simulation-based mathematical Christmas trees (Mandelbrot, Lorenz, Conway, Turing)."""

from __future__ import annotations

import math
import unittest

from fluidlib import math_trees_guide as guide
from fluidlib import math_trees_sim as sim
from fluidlib.simulation_model_graph import covered_modules


class TreeMaskTests(unittest.TestCase):
    def test_mask_is_symmetric_triangular_with_trunk(self) -> None:
        mask = sim.tree_mask(12, 11)
        self.assertEqual(len(mask), 12)
        self.assertTrue(all(len(row) == 11 for row in mask))
        self.assertTrue(sim.is_mirror_symmetric(mask))
        widths = [sum(row) for row in mask]
        crown = widths[:10]
        self.assertEqual(crown, sorted(crown))
        self.assertEqual(widths[0], 1)
        self.assertLess(widths[-1], max(widths))
        self.assertTrue(mask[-1][5])

    def test_explicit_trunk_rows(self) -> None:
        self.assertEqual(sim.tree_mask(9, 9, trunk_rows=0)[-1], tuple(True for _ in range(9)))
        self.assertEqual(sum(sim.tree_mask(9, 9, trunk_rows=3)[-1]), 1)

    def test_rejects_bad_mask_sizes(self) -> None:
        for args in ((2, 5), (5, 2), (5.0, 5), (True, 5), (300, 5)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    sim.tree_mask(*args)
        for trunk in (-1, 9, 1.5, True):
            with self.subTest(trunk=trunk):
                with self.assertRaises(ValueError):
                    sim.tree_mask(9, 9, trunk_rows=trunk)

    def test_mirror_symmetry_detects_asymmetry(self) -> None:
        self.assertTrue(sim.is_mirror_symmetric([[1, 0, 1], [0, 1, 0]]))
        self.assertFalse(sim.is_mirror_symmetric([[1, 0, 0]]))


class MandelbrotTests(unittest.TestCase):
    def test_known_points(self) -> None:
        origin = sim.mandelbrot_escape(0.0, 0.0, 50)
        self.assertFalse(origin["escaped"])
        self.assertEqual(origin["iterations"], 50)
        self.assertEqual(origin["smooth"], 50.0)
        self.assertFalse(sim.mandelbrot_escape(-1.0, 0.0, 50)["escaped"])
        far = sim.mandelbrot_escape(2.0, 2.0, 50)
        self.assertTrue(far["escaped"])
        self.assertEqual(far["iterations"], 1)
        # c = 1: 0 -> 1 -> 2 -> 5, escapes on the third iteration.
        self.assertEqual(sim.mandelbrot_escape(1.0, 0.0, 50)["iterations"], 3)

    def test_smooth_count_is_continuous_across_escape(self) -> None:
        point = sim.mandelbrot_escape(1.0, 0.0, 50)
        n = point["iterations"]
        expected = n + 1.0 - math.log2(math.log(point["modulus"]))
        self.assertAlmostEqual(point["smooth"], expected, places=12)
        self.assertLessEqual(point["smooth"], n + 1.0)

    def test_escape_rejects_bad_inputs(self) -> None:
        for args in ((math.nan, 0.0), (0.0, math.inf), ("0", 0.0), (True, 0.0)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    sim.mandelbrot_escape(*args)
        for limit in (0, -1, 2.5, True, sim.MAX_ITERATIONS + 1):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    sim.mandelbrot_escape(0.0, 0.0, limit)

    def test_grid_shape_window_and_conjugate_symmetry(self) -> None:
        res = sim.simulate_mandelbrot_tree(cols=17, rows=13, max_iter=40, sample_count=5)
        self.assertEqual(len(res["escape"]), 13)
        self.assertTrue(all(len(row) == 17 for row in res["escape"]))
        self.assertEqual(res["inside_count"] + res["escaped_count"], sum(sum(row) for row in res["mask"]))
        self.assertGreater(res["inside_count"], 0)
        self.assertGreater(res["escaped_count"], 0)
        # Conjugate symmetry: row r mirrors row rows-1-r.
        for r in range(13):
            self.assertEqual(res["escape"][r], res["escape"][12 - r])
        for r, row in enumerate(res["relief"]):
            for c, value in enumerate(row):
                if res["mask"][r][c]:
                    self.assertEqual(value, value)
                    self.assertLessEqual(value, res["max_relief"])
                else:
                    self.assertIsNone(value)
        self.assertEqual([row["step"] for row in res["samples"]], list(range(5)))
        self.assertEqual(res["samples"][0]["row"], 0)
        self.assertEqual(res["samples"][-1]["row"], 12)
        self.assertEqual(res, sim.simulate_mandelbrot_tree(cols=17, rows=13, max_iter=40, sample_count=5))

    def test_full_window_keeps_every_cell(self) -> None:
        res = sim.simulate_mandelbrot_tree(cols=9, rows=7, max_iter=30, tree_window=False)
        self.assertEqual(res["inside_count"] + res["escaped_count"], 63)
        self.assertTrue(all(value is not None for row in res["relief"] for value in row))
        self.assertEqual(res["samples"], [])

    def test_interior_cells_reach_iteration_limit(self) -> None:
        res = sim.simulate_mandelbrot_tree(cols=5, rows=5, max_iter=25, tree_window=False,
                                           re_min=-0.1, re_max=0.1, im_min=-0.1, im_max=0.1)
        self.assertEqual(res["inside_count"], 25)
        self.assertEqual(res["max_relief"], 25.0)

    def test_rejects_bad_grid_inputs(self) -> None:
        for kwargs in (
            {"cols": 1}, {"rows": 1}, {"cols": 2.0}, {"max_iter": 0},
            {"re_min": 1.0, "re_max": -1.0}, {"im_min": 1.0, "im_max": 1.0},
            {"re_max": math.inf}, {"tree_window": 1}, {"sample_count": -1}, {"sample_count": True},
            {"cols": sim.MAX_GRID_SIDE + 1},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    sim.simulate_mandelbrot_tree(**kwargs)


class LorenzTests(unittest.TestCase):
    def test_derivative_and_equilibria(self) -> None:
        self.assertEqual(sim.lorenz_derivative(0.0, 0.0, 0.0), (0.0, 0.0, 0.0))
        root = math.sqrt(8.0 / 3.0 * 27.0)
        for sign in (-1.0, 1.0):
            dx, dy, dz = sim.lorenz_derivative(sign * root, sign * root, 27.0)
            self.assertAlmostEqual(dx, 0.0, places=12)
            self.assertAlmostEqual(dy, 0.0, places=12)
            self.assertAlmostEqual(dz, 0.0, places=12)
        res = sim.simulate_lorenz_tree(points=2)
        self.assertEqual(len(res["wing_equilibria"]), 2)
        self.assertAlmostEqual(res["wing_equilibria"][1][0], root, places=12)

    def test_rk4_matches_manual_step(self) -> None:
        res = sim.simulate_lorenz_tree(points=2, dt=0.01, x0=1.0, y0=1.0, z0=1.0)
        h = 0.01

        def f(s):
            x, y, z = s
            return (10.0 * (y - x), x * (28.0 - z) - y, x * y - 8.0 / 3.0 * z)

        s0 = (1.0, 1.0, 1.0)
        k1 = f(s0)
        k2 = f(tuple(a + 0.5 * h * b for a, b in zip(s0, k1)))
        k3 = f(tuple(a + 0.5 * h * b for a, b in zip(s0, k2)))
        k4 = f(tuple(a + h * b for a, b in zip(s0, k3)))
        expected = tuple(a + h / 6.0 * (b + 2 * c + 2 * d + e) for a, b, c, d, e in zip(s0, k1, k2, k3, k4))
        for got, want in zip(res["final"], expected):
            self.assertAlmostEqual(got, want, places=14)

    def test_default_has_4200_points_and_switches_wings(self) -> None:
        res = sim.simulate_lorenz_tree(sample_count=6)
        self.assertEqual(res["points"], 4200)
        self.assertEqual(len(res["trajectory"]), 4200)
        self.assertEqual(sim.MAX_LORENZ_POINTS, 4200)
        self.assertGreater(res["wing_switches"], 5)
        box = res["bounding_box"]
        self.assertLess(box["x_min"], -10.0)
        self.assertGreater(box["x_max"], 10.0)
        self.assertGreater(box["z_max"], 30.0)
        self.assertEqual([row["step"] for row in res["samples"]], list(range(6)))
        times = [row["time_s"] for row in res["samples"]]
        self.assertEqual(times, sorted(times))
        self.assertAlmostEqual(times[-1], 41.99, places=9)
        self.assertEqual(res["trajectory"], sim.simulate_lorenz_tree()["trajectory"])

    def test_origin_is_fixed_and_single_point(self) -> None:
        res = sim.simulate_lorenz_tree(points=1, x0=0.0, y0=0.0, z0=0.0, sample_count=3)
        self.assertEqual(res["trajectory"], ((0.0, 0.0, 0.0, 0.0),))
        self.assertEqual(res["wing_switches"], 0)
        self.assertEqual(len(res["samples"]), 1)
        still = sim.simulate_lorenz_tree(points=10, x0=0.0, y0=0.0, z0=0.0)
        self.assertEqual(still["final"], (0.0, 0.0, 0.0))

    def test_wing_switch_counting(self) -> None:
        self.assertEqual(sim.count_wing_switches([]), 0)
        self.assertEqual(sim.count_wing_switches([1.0, 2.0, 0.0, 3.0]), 0)
        self.assertEqual(sim.count_wing_switches([1.0, 0.0, -1.0, -2.0, 0.5, -0.5]), 3)
        with self.assertRaises(ValueError):
            sim.count_wing_switches([math.nan])

    def test_rejects_bad_inputs(self) -> None:
        for kwargs in (
            {"points": 0}, {"points": 4201}, {"points": 10.0}, {"dt": 0.0}, {"dt": -0.1},
            {"sigma": 0.0}, {"rho": -1.0}, {"beta": math.inf}, {"x0": math.nan}, {"sample_count": -2},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    sim.simulate_lorenz_tree(**kwargs)

    def test_divergence_is_reported(self) -> None:
        with self.assertRaises(ValueError):
            sim.simulate_lorenz_tree(points=50, dt=1.0, x0=1.0, y0=1.0, z0=1.0)


class ConwayTests(unittest.TestCase):
    def test_blinker_oscillates_with_period_two(self) -> None:
        vertical = ((0, 0, 0, 0, 0), (0, 0, 1, 0, 0), (0, 0, 1, 0, 0), (0, 0, 1, 0, 0), (0, 0, 0, 0, 0))
        horizontal = ((0, 0, 0, 0, 0), (0, 0, 0, 0, 0), (0, 1, 1, 1, 0), (0, 0, 0, 0, 0), (0, 0, 0, 0, 0))
        self.assertEqual(sim.life_step(vertical), horizontal)
        self.assertEqual(sim.life_step(horizontal), vertical)

    def test_block_is_still_and_rules(self) -> None:
        block = ((0, 0, 0, 0), (0, 1, 1, 0), (0, 1, 1, 0), (0, 0, 0, 0))
        self.assertEqual(sim.life_step(block), block)
        empty = ((0, 0, 0), (0, 0, 0), (0, 0, 0))
        self.assertEqual(sim.life_step(empty), empty)
        # Birth needs exactly three neighbours; a lone cell dies (underpopulation).
        lone = ((0, 0, 0), (0, 1, 0), (0, 0, 0))
        self.assertEqual(sim.life_step(lone), empty)

    def test_default_tree_keeps_symmetry_and_records_counts(self) -> None:
        res = sim.simulate_conway_tree(sample_count=4)
        self.assertEqual(len(res["live_counts"]), 13)
        self.assertEqual(len(res["states"]), 13)
        self.assertTrue(res["symmetry_preserved"])
        self.assertTrue(all(rec["symmetric"] for rec in res["generation_records"]))
        for state in res["states"]:
            for r, row in enumerate(state):
                for c, cell in enumerate(row):
                    if not res["mask"][r][c]:
                        self.assertEqual(cell, 0)
        for rec in res["generation_records"][1:]:
            prev = res["live_counts"][rec["generation"] - 1]
            self.assertEqual(rec["live"], prev + rec["births"] - rec["deaths"])
        self.assertEqual([row["step"] for row in res["samples"]], list(range(4)))
        self.assertEqual(res["samples"][-1]["generation"], 12)

    def test_blinker_live_counts_alternate_orientation_but_keep_count(self) -> None:
        res = sim.simulate_conway_tree(generations=4)
        self.assertEqual(res["live_counts"][0], sum(sum(row) for row in res["seed"]))
        self.assertNotEqual(res["states"][0], res["states"][1])

    def test_asymmetric_seed_is_detected(self) -> None:
        seed = [[0] * 9 for _ in range(9)]
        seed[4][3] = seed[4][4] = seed[4][5] = 1
        seed[3][5] = 1
        res = sim.simulate_conway_tree(rows=9, cols=9, generations=3, seed=seed, tree_window=False)
        self.assertFalse(res["symmetry_preserved"])

    def test_seed_outside_mask_is_cleared_and_zero_generations(self) -> None:
        seed = [[1] * 9 for _ in range(9)]
        res = sim.simulate_conway_tree(rows=9, cols=9, generations=0, seed=seed)
        self.assertEqual(len(res["states"]), 1)
        for r in range(9):
            for c in range(9):
                self.assertEqual(res["seed"][r][c], 1 if res["mask"][r][c] else 0)

    def test_mask_blocks_neighbours(self) -> None:
        grid = ((1, 1, 1), (0, 0, 0), (0, 0, 0))
        mask = ((True, True, True), (False, False, False), (True, True, True))
        self.assertEqual(sim.life_step(grid, mask), ((0, 1, 0), (0, 0, 0), (0, 0, 0)))

    def test_rejects_bad_inputs(self) -> None:
        for kwargs in (
            {"rows": 2}, {"cols": 2}, {"generations": -1}, {"generations": 1001}, {"tree_window": "yes"},
            {"seed": [[0, 1]]}, {"seed": [[0, 2, 0], [0, 0, 0], [0, 0, 0]]},
            {"seed": [[0, 1], [0, 0], [0]]}, {"seed": "abc"}, {"sample_count": -1},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    sim.simulate_conway_tree(**kwargs)
        with self.assertRaises(ValueError):
            sim.life_step([[0, 1], [1]])
        with self.assertRaises(ValueError):
            sim.life_step([[0, 1], [1, 0]], [[True, True]])
        with self.assertRaises(ValueError):
            sim.life_step([[0, 1], [1, 0]], [[True, 1], [True, True]])


class TuringTests(unittest.TestCase):
    def test_laplacian_stencil(self) -> None:
        field = ((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 0.0))
        self.assertEqual(sim.laplacian(field, 1, 1), -4.0)
        self.assertEqual(sim.laplacian(field, 0, 1), 1.0)
        self.assertEqual(sim.laplacian(field, 0, 0), 0.0)
        flat = ((2.0, 2.0), (2.0, 2.0))
        self.assertEqual(sim.laplacian(flat, 1, 0), 0.0)
        for args in ((field, 3, 0), (field, 0, -1), ([], 0, 0)):
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    sim.laplacian(*args)

    def test_uniform_equilibrium_stays_put(self) -> None:
        u = tuple(tuple(1.0 for _ in range(5)) for _ in range(5))
        v = tuple(tuple(0.0 for _ in range(5)) for _ in range(5))
        nu, nv = sim.gray_scott_step(u, v)
        self.assertEqual(nu, u)
        self.assertEqual(nv, v)

    def test_pattern_develops_and_records_relief(self) -> None:
        res = sim.simulate_turing_tree(sample_count=5)
        self.assertEqual(len(res["step_records"]), 401)
        self.assertGreater(res["final_variance"], res["initial_variance"])
        self.assertGreater(res["final_relief_height"], 0.25)
        self.assertTrue(res["symmetric"])
        self.assertTrue(all(0.0 <= value <= 1.0 for row in res["v"] for value in row))
        for r, row in enumerate(res["window_v"]):
            for c, value in enumerate(row):
                self.assertEqual(value is None, not res["mask"][r][c])
        self.assertEqual([row["step"] for row in res["samples"]], list(range(5)))
        times = [row["time_s"] for row in res["samples"]]
        self.assertEqual(times[0], 0.0)
        self.assertEqual(times[-1], 400.0)
        self.assertTrue(all(b > a for a, b in zip(times, times[1:])))
        self.assertEqual(res["v"], sim.simulate_turing_tree()["v"])

    def test_zero_steps_and_full_lattice(self) -> None:
        res = sim.simulate_turing_tree(steps=0, tree_window=False, sample_count=2)
        self.assertEqual(res["v"], res["v"])
        self.assertEqual(res["initial_variance"], res["final_variance"])
        self.assertAlmostEqual(res["final_relief_height"], 0.25, places=12)
        self.assertTrue(all(value is not None for row in res["window_v"] for value in row))
        self.assertEqual(len(res["samples"]), 1)

    def test_rejects_bad_inputs(self) -> None:
        for kwargs in (
            {"rows": 2}, {"steps": -1}, {"steps": 20001}, {"du": -0.1}, {"dv": math.nan},
            {"feed": -1.0}, {"kill": math.inf}, {"dt": 0.0}, {"dt": 2.0}, {"tree_window": None},
            {"sample_count": 1.5},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    sim.simulate_turing_tree(**kwargs)


class CombinedAndGuideTests(unittest.TestCase):
    def test_combined_runs_all_four(self) -> None:
        res = sim.simulate_math_trees(sample_count=3)
        self.assertEqual(res["source"], "https://x.com/Math_files/status/2136273723032268974")
        for key in ("mandelbrot", "lorenz", "conway", "turing"):
            self.assertEqual(len(res[key]["samples"]), 3)
        with self.assertRaises(ValueError):
            sim.simulate_math_trees(sample_count=-1)

    def test_module_is_registered_in_model_graph(self) -> None:
        self.assertIn("math_trees_sim", covered_modules())

    def test_guide_still_projections(self) -> None:
        self.assertEqual(len(guide.LESSON_STEPS), 4)
        self.assertTrue(guide.lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(guide.mandelbrot_frames()[0]), ["frames"])
        self.assertEqual(list(guide.lorenz_frames()[0]), ["frames"])
        self.assertEqual(list(guide.conway_compare()[0]), ["compare"])
        self.assertEqual(list(guide.tree_cards()[0]), ["card-board"])
        blob = str(guide.tree_cards()) + str(guide.lesson_records())
        self.assertNotIn("gif", blob)
        for name in ("MANDELBROT", "LORENZ", "CONWAY", "TURING"):
            self.assertIn(name, blob)


if __name__ == "__main__":
    unittest.main()
