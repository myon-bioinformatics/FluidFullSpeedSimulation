"""Acceptance and still-projection checks for the golden spiral."""

import math
import json
import unittest
from pathlib import Path

from fluidlib.golden_spiral_guide import (
    LESSON_STEPS,
    quarter_turn_compare,
    spiral_label_bento,
    spiral_lesson_records,
    spiral_stages_board,
    spiral_table_frames,
)
from fluidlib.golden_spiral_sim import (
    DEFAULT_RATIO_TOL,
    radius_spatial_record,
    sample_golden_spiral,
    spiral_spatial_record,
)
from fluidlib.ssis_fresnel_afir_bind import load_golden_spiral_reference
from scripts.golden_spiral import DOC, observations, report


class GoldenSpiralSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_golden_spiral_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_golden_spiral_geometry_reference.py",
        )
        facts = ref.golden_spiral_geometry_facts()
        self.assertTrue(facts["is_geometry"])
        self.assertFalse(facts["is_dissipation_law"])
        self.assertFalse(facts["golden_spin_conserves_energy"])
        self.assertAlmostEqual(
            ref.golden_spiral_radius(0.5 * math.pi) / ref.golden_spiral_radius(0.0),
            ref.golden_ratio(),
            places=14,
        )

    def test_quarter_turn_multiplies_radius_by_phi(self) -> None:
        res = sample_golden_spiral(a=1.0)
        self.assertTrue(res["quarter_turn_accepted"])
        self.assertLess(res["max_quarter_ratio_err"], 1e-12)
        self.assertTrue(res["is_geometry"])
        self.assertFalse(res["is_dissipation_law"])
        self.assertFalse(res["golden_spin_conserves_energy"])
        self.assertFalse(res["stops_rotational_drag_decay"])
        self.assertFalse(res["animation_played"])
        other = sample_golden_spiral(a=2.0)
        self.assertTrue(other["quarter_turn_accepted"])
        self.assertAlmostEqual(other["samples"][0]["radius"], 2.0, places=12)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            sample_golden_spiral(a=0.0)
        with self.assertRaises(ValueError):
            sample_golden_spiral(n_theta=3)
        with self.assertRaises(ValueError):
            sample_golden_spiral(theta_max=0.1)

    def test_spatial_records_are_samples(self) -> None:
        res = observations()
        spiral = spiral_spatial_record(res)
        radius = radius_spatial_record(res)
        self.assertEqual(spiral["elements"][0]["name"], "golden_spiral")
        self.assertEqual(len(spiral["elements"][0]["points"]), 17)
        self.assertEqual(len(radius["elements"][0]["points"]), 17)


class GoldenSpiralDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = spiral_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = spiral_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = spiral_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = spiral_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = quarter_turn_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = spiral_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("r(θ) = a exp(k θ)", source)
        self.assertIn("エネルギー保存ではない", source)
        self.assertNotIn("gif-series", source)

    def test_published_error_uses_acceptance_bound_without_hiding_failures(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        # Windows and Ubuntu libm observations differ by one ulp.
        for error in (0.0, 2.220446049250313e-16, 4.440892098500626e-16,
                      math.nextafter(DEFAULT_RATIO_TOL, 0.0)):
            with self.subTest(error=error):
                observed = dict(res, max_quarter_ratio_err=error, quarter_turn_accepted=True)
                self.assertEqual(report(source, observed), source)
                self.assertEqual(observed["max_quarter_ratio_err"], error)
        for error in (DEFAULT_RATIO_TOL, 1.25e-9):
            with self.subTest(error=error):
                observed = dict(res, max_quarter_ratio_err=error, quarter_turn_accepted=False)
                rendered = report(source, observed)
                self.assertIn(f"| 四分の一回転比の最大誤差 | {error:.3e} |", rendered)
                self.assertIn("| 四分の一回転を受け入れ | false |", rendered)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.golden_spiral import rich_markdown, template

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
        from scripts.golden_spiral import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
