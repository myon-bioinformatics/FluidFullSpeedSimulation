"""Acceptance and still-projection checks for the residue theorem."""

import cmath
import math
import json
import unittest

from fluidlib.residue_theorem_sim import (
    DEFAULT_POLES,
    circle_polyline,
    contour_focus,
    contour_integral,
    contour_samples_for,
    contour_spatial_record,
    simulate_residue_theorem,
)
from fluidlib.timeline import card_board_records, compare_records, state_frames_records
from scripts.residue_theorem import DOC, numeric_frames, observations, report, stages_board, theorem_compare


class ResidueTheoremSimTests(unittest.TestCase):
    def test_accepts_cauchy_and_residue_theorem(self) -> None:
        res = simulate_residue_theorem(contour_samples=512, sample_count=8)
        self.assertEqual(len(res["samples"]), 8)
        self.assertEqual(res["pole_count"], 3)
        self.assertAlmostEqual(res["residue_sum"], 4.0)
        self.assertLess(res["holomorphic_integral_abs"], 1e-12)
        self.assertLess(res["one_over_z_error"], 1e-12)
        self.assertLess(res["residue_theorem_error"], 1e-10)
        self.assertLess(res["max_laurent_non_residue_error"], 1e-12)
        self.assertLess(res["laurent_residue_error"], 1e-12)
        self.assertEqual(res["cauchy_riemann_residual"], 0.0)
        self.assertAlmostEqual(res["expected_integral_im"], 2.0 * math.pi * 4.0, places=12)

    def test_sample_count_caps_observations(self) -> None:
        # sample_indices(n-1, count) returns every index once count >= n.
        partial = simulate_residue_theorem(contour_samples=8, sample_count=5)
        self.assertEqual(len(partial["samples"]), 5)
        baseline = simulate_residue_theorem(contour_samples=8, sample_count=8)
        self.assertEqual(len(baseline["samples"]), 8)
        self.assertEqual(simulate_residue_theorem(contour_samples=8, sample_count=1000), baseline)

    def test_rejects_pole_outside_or_on_contour(self) -> None:
        with self.assertRaises(ValueError):
            simulate_residue_theorem(poles=(1.0 + 0j,), residues=(1.0,))
        with self.assertRaises(ValueError):
            simulate_residue_theorem(poles=(0.5,), residues=(1.0, 2.0))
        with self.assertRaises(ValueError):
            simulate_residue_theorem(contour_samples=4)
        with self.assertRaises(ValueError):
            contour_integral(lambda z: z, samples=4)

    def test_circle_polyline_closes(self) -> None:
        pts = circle_polyline(0.2 + 0.1j, 0.3, 12)
        self.assertEqual(pts[0], pts[-1])
        self.assertEqual(len(pts), 13)

    def test_spatial_record_has_outer_and_inner_circles(self) -> None:
        spatial = contour_spatial_record(poles=DEFAULT_POLES)
        self.assertEqual(spatial["title"], "閉路 C と内部の孤立特異点")
        self.assertEqual(len(spatial["anchors"]), 3)
        names = [el["name"] for el in spatial["elements"]]
        self.assertEqual(names, ["C", "C1", "C2", "C3"])
        self.assertEqual(spatial["elements"][0]["points"][0], spatial["elements"][0]["points"][-1])


class NearContourQuadratureTests(unittest.TestCase):
    """#196: poles close to C, fixed midpoint vs pole-aware nodes with bounded resolution."""

    def test_fixed_midpoint_reproduces_reported_near_contour_errors(self) -> None:
        f = lambda z: 1.0 / (z - 0.99)  # noqa: E731
        for samples, error in ((256, 0.445503), (512, 0.036381)):
            with self.subTest(samples=samples):
                self.assertAlmostEqual(abs(contour_integral(f, samples=samples) - 2j * math.pi), error, places=6)
        self.assertLess(abs(contour_integral(f, samples=4096) - 2j * math.pi), 1e-13)

    def test_pole_aware_nodes_converge_for_near_contour_poles(self) -> None:
        for rho in (0.0, 0.9, 0.99, 0.999, 0.9999):
            for angle in (0.0, 1.0, -2.5, math.pi):
                pole = rho * cmath.exp(1j * angle)
                with self.subTest(rho=rho, angle=angle):
                    res = simulate_residue_theorem(None, poles=(pole,), residues=(1.0,))
                    n = res["contour_samples"]
                    self.assertEqual(res["quadrature"], "pole_aware")
                    self.assertEqual(res["multi_pole_evaluations"], n)
                    self.assertEqual(n % 8, 0)
                    self.assertLessEqual(n, 2120)
                    self.assertLess(res["residue_theorem_error"], 2e-12)
                    self.assertLess(res["convergence_rate"], 1.0 - math.sqrt(1.0 - rho) + 1e-12)
                    self.assertAlmostEqual(res["fixed_convergence_rate"], rho, places=12)
                    if rho:
                        self.assertGreater(res["fixed_midpoint_error"], 1e3 * res["residue_theorem_error"])
                        self.assertAlmostEqual(complex(*res["focus"]) / abs(complex(*res["focus"])), pole / rho, places=12)

    def test_same_node_count_improves_over_fixed_midpoint(self) -> None:
        for rho, samples in ((0.99, 256), (0.99, 512), (0.999, 512)):
            with self.subTest(rho=rho, samples=samples):
                res = simulate_residue_theorem(samples, poles=(rho,), residues=(1.0,))
                self.assertEqual(res["multi_pole_evaluations"], samples)
                self.assertLess(res["residue_theorem_error"], 1e-8)
                self.assertGreater(res["fixed_midpoint_error"], 1e-2)

    def test_multiple_signed_and_clustered_residues(self) -> None:
        cases = (
            ((0.99, 0.99j, -0.5 - 0.5j), (1.0, -2.0, 0.5)),
            ((0.99, 0.99 * cmath.exp(0.05j)), (1.0, -3.0)),
            ((0.99, -0.99), (1.0, -2.0)),
        )
        for poles, residues in cases:
            with self.subTest(poles=poles):
                res = simulate_residue_theorem(None, poles=poles, residues=residues)
                self.assertLess(res["residue_theorem_error"], 2e-12)
                self.assertAlmostEqual(res["expected_integral_im"], 2.0 * math.pi * sum(residues), places=12)
                self.assertEqual(res["multi_pole_evaluations"], res["contour_samples"])
        clustered = simulate_residue_theorem(None, poles=cases[1][0], residues=cases[1][1])
        self.assertLess(clustered["contour_samples"], 256)
        self.assertGreater(clustered["fixed_midpoint_error"], 1.0)

    def test_reparameterized_sum_is_independent_numerical_integration(self) -> None:
        pole = 0.99 * cmath.exp(0.7j)
        focus, rate = contour_focus([pole])
        n = contour_samples_for(rate)
        calls = []

        def f(z: complex) -> complex:
            calls.append(z)
            return cmath.exp(z) / (z - pole)

        value = contour_integral(f, samples=2 * n, focus=focus)
        self.assertEqual(len(calls), 2 * n)
        self.assertTrue(all(abs(abs(z) - 1.0) < 1e-14 for z in calls))
        self.assertLess(abs(value - 2j * math.pi * cmath.exp(pole)), 1e-12)
        for power in (-2, -1, 0, 1):
            with self.subTest(power=power):
                target = 2j * math.pi if power == -1 else 0j
                self.assertLess(abs(contour_integral(lambda z, p=power: z**p, samples=2 * n, focus=focus) - target), 1e-12)

    def test_radius_and_center_scale_the_focus(self) -> None:
        res = simulate_residue_theorem(256, radius=2.0, poles=(1.98j,), residues=(-1.5,))
        self.assertLess(res["residue_theorem_error"], 1e-12)
        self.assertGreater(res["fixed_midpoint_error"], 0.1)
        focus, rate = contour_focus([0.2 + 0.99 * 0.5j], center=0.2j, radius=0.5)
        self.assertLess(abs(contour_integral(lambda z: 1.0 / (z - (0.2 + 0.495j)), center=0.2j, radius=0.5,
                                             samples=contour_samples_for(rate), focus=focus) - 2j * math.pi), 2e-12)

    def test_fixed_rule_and_default_observations_are_unchanged(self) -> None:
        fixed = simulate_residue_theorem(256, poles=(0.99,), residues=(1.0,), pole_aware=False)
        self.assertEqual(fixed["quadrature"], "midpoint")
        self.assertEqual(fixed["focus"], (0.0, 0.0))
        self.assertEqual(fixed["residue_theorem_error"], fixed["fixed_midpoint_error"])
        f = lambda z: 1.0 / (z - 0.25)  # noqa: E731
        self.assertEqual(contour_integral(f, samples=64), contour_integral(f, samples=64, focus=0j))
        self.assertEqual(contour_focus(DEFAULT_POLES)[0], 0j)

    def test_rejects_invalid_quadrature_inputs(self) -> None:
        for focus in (1.0, 1j, -2.0, complex(math.nan, 0.0)):
            with self.subTest(focus=focus), self.assertRaises(ValueError):
                contour_integral(lambda z: z, samples=8, focus=focus)
        for poles in ((), (1.0,), (0.5, -1.0j)):
            with self.subTest(poles=poles), self.assertRaises(ValueError):
                contour_focus(poles)
        for kwargs in ({"rate": 1.0}, {"rate": -0.1}, {"rate": math.inf}, {"rate": 0.5, "tolerance": 1.0},
                       {"rate": 0.5, "tolerance": 0.0}, {"rate": 0.5, "max_samples": 0}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                contour_samples_for(**kwargs)
        with self.assertRaises(ValueError):
            simulate_residue_theorem(None, poles=(0.9999, -0.9999), residues=(1.0, 1.0))
        with self.assertRaises(ValueError):
            simulate_residue_theorem(None, poles=(1.0,), residues=(1.0,))
        with self.assertRaises(ValueError):
            simulate_residue_theorem(pole_aware=1)
        self.assertEqual(contour_samples_for(0.0), 8)
        self.assertEqual(contour_samples_for(0.5, tolerance=1e-3), 16)


class ResidueTheoremDocsTests(unittest.TestCase):
    def test_markdown_roundoff_is_stable_without_hiding_larger_errors(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        for error in (0.0, 4.967e-16, 4.988e-16, 9.999e-13):
            with self.subTest(error=error):
                self.assertEqual(report(source, dict(res, holomorphic_integral_abs=error)), source)
        for error in (1e-12, 1.25e-9):
            with self.subTest(error=error):
                self.assertIn(f"| 正則 z² の |∫| | {error:.3e} |",
                              report(source, dict(res, holomorphic_integral_abs=error)))

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("留数定理", source)
        self.assertNotIn("gif-series", source)
        for row in (
            "| 正則 z² の |∫| | `< 1e-12` |",
            "| 複数極の |∫ − 2πi Σ Res| | `< 1e-12` |",
        ):
            self.assertIn(row, source)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 8)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        self.assertTrue(frames[0]["frames"].get("guide"))
        duel = theorem_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        # Helpers stay within timeline contracts.
        state_frames_records(
            {"A": {"x": 1.0}, "B": {"x": 2.0}}, title="x", guide=True
        )
        card_board_records(
            title="t", cards=({"id": "a", "title": "A", "lines": ["1"]},), columns=1
        )
        compare_records(
            title="c",
            left={"label": "L", "metrics": {"n": 0.0}},
            right={"label": "R", "metrics": {"n": 1.0}},
        )

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.residue_theorem import DOC, observations, report, rich_markdown, template

        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(), res).split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))
        self.assertIn("## 再現手順", DOC.read_text(encoding="utf-8"))
        self.assertIn("```toon", DOC.read_text(encoding="utf-8"))

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.residue_theorem import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
