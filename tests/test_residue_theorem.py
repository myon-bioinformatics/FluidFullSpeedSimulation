"""Acceptance and still-projection checks for the residue theorem."""

import math
import unittest

from fluidlib.residue_theorem_sim import (
    DEFAULT_POLES,
    circle_polyline,
    contour_integral,
    contour_spatial_record,
    simulate_residue_theorem,
)
from fluidlib.timeline import card_board_records, compare_records, state_frames_records
from scripts.residue_theorem import DOC, RICH, numeric_frames, observations, report, stages_board, theorem_compare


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

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.residue_theorem import rich_markdown

        text = rich_markdown(DOC.read_text(encoding="utf-8"), observations(), toon=toon)
        self.assertEqual(text, RICH.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
