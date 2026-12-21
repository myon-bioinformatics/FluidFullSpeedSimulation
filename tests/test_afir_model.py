"""Acceptance and still-projection checks for AFIR model-descent stills."""

import json
import unittest
from pathlib import Path

from fluidlib.afir_model_guide import (
    LESSON_STEPS,
    afir_label_bento,
    afir_lesson_records,
    afir_stages_board,
    afir_table_frames,
    tilted_vs_unbiased_compare,
)
from fluidlib.afir_model_sim import (
    simulate_afir_model,
    tilted_spatial_record,
    unbiased_spatial_record,
)
from fluidlib.ssis_fresnel_afir_bind import load_afir_reference
from scripts.afir_model import DOC, observations, report


class AfirModelSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_afir_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_afir_linear_bias_reference.py",
        )
        self.assertEqual(ref.unbiased_model_barrier(), 1.0)
        facts = ref.video_afir_display_facts()
        self.assertEqual(facts["one_water_pass_height_ev"], 2.1)
        self.assertFalse(facts["model_reproduces_video_dft"])

    def test_discrete_descent_and_unbiased_barrier(self) -> None:
        res = simulate_afir_model()
        self.assertTrue(res["strong_crossed"])
        self.assertTrue(res["weak_returned"])
        self.assertAlmostEqual(res["model_barrier"], 1.0, places=12)
        self.assertAlmostEqual(res["unbiased_barrier_on_scan"], 1.0, places=12)
        self.assertFalse(res["dft_run"])
        self.assertFalse(res["model_reproduces_video_dft"])
        self.assertEqual(res["video_one_water_trials"], "0/96")
        self.assertEqual(res["video_two_water_trials"], "67/96")
        self.assertEqual(res["video_one_water_ev"], 2.1)
        self.assertEqual(res["video_two_water_ev"], 1.2)
        self.assertNotAlmostEqual(res["model_barrier"], 2.1, places=3)
        self.assertNotAlmostEqual(res["model_barrier"], 1.2, places=3)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_afir_model(eta=0.0)
        with self.assertRaises(ValueError):
            simulate_afir_model(path_samples=2)

    def test_spatial_records_are_barriers(self) -> None:
        res = observations()
        tilted = tilted_spatial_record(res)
        unbiased = unbiased_spatial_record(res)
        self.assertEqual(tilted["elements"][0]["name"], "tilted")
        self.assertEqual(unbiased["elements"][0]["name"], "unbiased")
        self.assertEqual(len(tilted["elements"][0]["points"]), 9)


class AfirModelDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = afir_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = afir_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = afir_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = afir_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = tilted_vs_unbiased_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = afir_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("0/96", source)
        self.assertIn("2.1 eV", source)
        self.assertIn("DFT", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.afir_model import rich_markdown, template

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
        from scripts.afir_model import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
