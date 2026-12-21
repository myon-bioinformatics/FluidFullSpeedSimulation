"""Acceptance and still-projection checks for tennis-racket stills."""

import json
import unittest
from pathlib import Path

from fluidlib.tennis_racket_guide import (
    LESSON_STEPS,
    omega_tilt_frames,
    residual_bento,
    stable_vs_intermediate_compare,
    tennis_lesson_records,
    tennis_stages_board,
)
from fluidlib.tennis_racket_sim import (
    _ssis,
    omega_spatial_record,
    simulate_tennis_racket,
    tilt_spatial_record,
)
from scripts.tennis_racket import DOC, observations, report


class TennisRacketSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_tennis_racket_reference.py",
        )
        mapped = ref.video_axes_to_body_rates(1.0, 2.0, 3.0)
        self.assertEqual(mapped["p_rad_s"], 1.0)
        self.assertEqual(mapped["q_rad_s"], 2.0)
        self.assertEqual(mapped["r_rad_s"], 3.0)
        self.assertEqual(mapped["ix_kg_m2"], 0.42)
        self.assertEqual(mapped["iy_kg_m2"], 0.75)
        self.assertEqual(mapped["iz_kg_m2"], 1.15)
        self.assertAlmostEqual(ref.intermediate_axis_growth_rate(), 6.569363062410023, places=12)
        self.assertEqual(ref.VIDEO_LAMBDA_ROUNDED_S_INV, 6.5)
        self.assertEqual(ref.VIDEO_FLIP_INTERVAL_S, 1.7)

    def test_discrete_acceptance(self) -> None:
        res = simulate_tennis_racket(sample_count=5)
        self.assertEqual(res["i1_kg_m2"], 0.42)
        self.assertEqual(res["i2_kg_m2"], 0.75)
        self.assertEqual(res["i3_kg_m2"], 1.15)
        self.assertTrue(res["nudge_is_model_parameter"])
        self.assertFalse(res["nudge_printed_on_video"])
        self.assertTrue(res["conservation_accepted"])
        self.assertLess(res["max_l_error"], res["l_tolerance"])
        self.assertLess(res["max_ke_error"], res["ke_tolerance"])
        self.assertTrue(res["omega2_reversed"])
        self.assertTrue(res["axis2_flipped"])
        self.assertGreater(res["axis2_max_tilt_deg"], 170.0)
        self.assertTrue(res["stable_axes_near_initial"])
        self.assertLess(res["axis1_max_tilt_deg"], res["stable_tilt_tolerance_deg"])
        self.assertLess(res["axis3_max_tilt_deg"], res["stable_tilt_tolerance_deg"])
        self.assertTrue(res["axis1_stable"])
        self.assertTrue(res["axis2_unstable"])
        self.assertTrue(res["axis3_stable"])
        self.assertIsNotNone(res["mean_flip_interval_s"])
        self.assertGreater(res["mean_flip_interval_s"], 1.0)
        self.assertNotAlmostEqual(res["mean_flip_interval_s"], 1.7, places=2)
        self.assertGreater(res["flip_vs_printed_s"], 0.05)
        self.assertGreater(res["lambda_vs_printed"], 0.05)
        self.assertEqual(len(res["intermediate"]["samples"]), 5)
        self.assertNotIn("rigid_body_6dof_sim", res["ssis_source"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_tennis_racket(i1_kg_m2=0.0)
        with self.assertRaises(ValueError):
            simulate_tennis_racket(dt_s=-0.1)
        with self.assertRaises(ValueError):
            simulate_tennis_racket(steps=1)
        with self.assertRaises(ValueError):
            simulate_tennis_racket(nudge_fraction=0.0)

    def test_spatial_records(self) -> None:
        res = observations()
        omega = omega_spatial_record(res)
        self.assertEqual(omega["elements"][0]["name"], "omega2")
        self.assertGreaterEqual(len(omega["elements"][0]["points"]), 2)
        tilt = tilt_spatial_record(res)
        self.assertEqual(tilt["elements"][0]["name"], "tilt2")
        self.assertIn("終点", tilt["anchors"])


class TennisRacketDocsTests(unittest.TestCase):
    def test_lesson_has_five_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 5)
        records = tennis_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 5)
        tabs = tennis_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = tennis_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = omega_tilt_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = stable_vs_intermediate_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = residual_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("テニスラケット", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("SSIS", source)
        self.assertIn("模型", source)

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.tennis_racket import DOC, observations, report, rich_markdown, template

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
        from scripts.tennis_racket import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)
        self.assertIn("bento", text)


if __name__ == "__main__":
    unittest.main()
