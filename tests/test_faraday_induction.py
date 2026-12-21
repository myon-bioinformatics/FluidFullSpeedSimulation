"""Acceptance and still-projection checks for Faraday induction stills."""

import math
import json
import unittest
from pathlib import Path

from fluidlib.faraday_induction_guide import (
    LESSON_STEPS,
    faraday_lesson_records,
    faraday_stages_board,
    fd_vs_closed_compare,
    numeric_frames,
)
from fluidlib.faraday_induction_sim import (
    _ssis,
    bar_spatial_record,
    flux_spatial_record,
    simulate_faraday_induction,
)
from scripts.faraday_induction import DOC, observations, report


class FaradayInductionSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_faraday_induction_reference.py",
        )
        self.assertEqual(ref.VIDEO_N_TURNS, 8)
        self.assertEqual(ref.VIDEO_B_TESLA, 0.5)
        self.assertEqual(ref.VIDEO_LENGTH_M, 0.2)
        flux = ref.uniform_flux(1.0, 1.0, math.radians(40.0))
        self.assertAlmostEqual(flux, math.cos(math.radians(40.0)), places=12)
        self.assertEqual(ref.faraday_emf(8.0, 0.0), 0.0)
        self.assertEqual(ref.lenz_emf_sign(1.0), -1)
        self.assertAlmostEqual(ref.motional_emf(0.5, 0.2, 2.20), 0.22, places=12)

    def test_discrete_acceptance(self) -> None:
        res = simulate_faraday_induction(sample_count=5)
        self.assertEqual(res["n_turns"], 8.0)
        self.assertAlmostEqual(res["still_emf_v"], 0.0, places=12)
        self.assertEqual(res["still_lenz_sign"], 0)
        self.assertEqual(res["rising_lenz_sign"], -1)
        self.assertEqual(res["falling_lenz_sign"], 1)
        self.assertLess(res["panel_flux_display_error"], 0.01)
        self.assertLess(res["max_fd_emf_error_v"], res["fd_tolerance_v"])
        self.assertTrue(res["fd_accepted"])
        self.assertLess(res["max_generator_sample_error_v"], 1e-12)
        self.assertLess(res["max_bar_speed_error_mps"], 1e-12)
        self.assertLess(res["max_bar_emf_error_v"], 1e-12)
        self.assertAlmostEqual(res["motional_example_v"], 0.22, places=12)
        self.assertLess(res["panel_generator_display_error"], 0.01)
        self.assertAlmostEqual(
            res["panel_generator_eps_over_max"], math.sin(math.radians(72.0)), places=12
        )
        self.assertEqual(len(res["samples"]), 5)
        for row in res["samples"]:
            self.assertIn(row["step"], range(res["generator_steps"] + 1))
        self.assertGreater(res["inductance_h"], 0.0)
        self.assertLess(res["self_emf_v"], 0.0)
        self.assertNotIn("mutual_inductance", res["ssis_source"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_faraday_induction(area_m2=0.0)
        with self.assertRaises(ValueError):
            simulate_faraday_induction(dt_s=-0.1)
        with self.assertRaises(ValueError):
            simulate_faraday_induction(generator_steps=1)
        with self.assertRaises(ValueError):
            simulate_faraday_induction(n_turns=0.0)

    def test_spatial_records(self) -> None:
        res = observations()
        flux = flux_spatial_record(res)
        self.assertEqual(flux["elements"][0]["name"], "generator flux")
        self.assertGreaterEqual(len(flux["elements"][0]["points"]), 2)
        bar = bar_spatial_record(res)
        self.assertEqual(bar["elements"][0]["name"], "bar x")
        self.assertEqual(len(bar["elements"][0]["points"]), res["bar_steps"] + 1)
        self.assertIn("終点", bar["anchors"])


class FaradayInductionDocsTests(unittest.TestCase):
    def test_lesson_has_six_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 6)
        records = faraday_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 6)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = faraday_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 6)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = fd_vs_closed_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        blob = str(board) + str(frames) + str(duel)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("ファラデー誘導", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("SSIS", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.faraday_induction import rich_markdown, template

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
        from scripts.faraday_induction import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
