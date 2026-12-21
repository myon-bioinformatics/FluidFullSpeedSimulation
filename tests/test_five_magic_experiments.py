"""Acceptance and still-projection checks for five illustrative experiments."""

import json
import unittest
from pathlib import Path

from fluidlib.five_magic_experiments_guide import (
    LESSON_STEPS,
    falling_vs_rest_compare,
    five_label_bento,
    five_lesson_records,
    five_stages_board,
    five_table_frames,
)
from fluidlib.five_magic_experiments_sim import (
    VIDEO_CHAIN_FALLING_MG,
    VIDEO_CHAIN_REST_MG,
    WAVE_STATES,
    chain_spatial_record,
    observe_five_magic_experiments,
)
from fluidlib.ssis_fresnel_afir_bind import (
    load_falling_chain_reference,
    load_illustrative_experiments_reference,
)
from scripts.five_magic_experiments import DOC, observations, report


class FiveMagicExperimentsSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_falling_chain_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_falling_chain_reference.py",
        )
        rest = ref.falling_chain_scale(10.0, mass_kg=1.0, length_m=1.0)
        self.assertFalse(rest["falling"])
        self.assertAlmostEqual(rest["scale_mass_kg"], 1.0, places=12)
        peak = ref.falling_chain_scale(rest["fall_duration_s"], mass_kg=1.0, length_m=1.0)
        self.assertAlmostEqual(peak["scale_mass_kg"], 3.0, places=12)
        facts = load_illustrative_experiments_reference().video_five_experiments_display_facts()
        self.assertFalse(facts["animation_is_measurement"])
        self.assertFalse(facts["waves_that_return"]["wave_speed_printed"])

    def test_labels_without_invented_measurements(self) -> None:
        res = observe_five_magic_experiments()
        self.assertEqual(res["wave_states"], WAVE_STATES)
        self.assertEqual(res["crystal_label"], "NaCl · TIME-LAPSE")
        self.assertEqual(res["snap_states"], ("RELAXING", "RELEASED"))
        self.assertFalse(res["printed_wave_speed"])
        self.assertFalse(res["printed_crystal_rate"])
        self.assertFalse(res["printed_wavelength"])
        self.assertFalse(res["printed_snap_delay"])
        self.assertFalse(res["invented_wave_speed"])
        self.assertFalse(res["invented_crystal_growth"])
        self.assertFalse(res["invented_wavelength"])
        self.assertFalse(res["invented_snap_delay"])
        self.assertTrue(res["reused_falling_chain_sim"])
        self.assertEqual(res["video_falling_mg"], VIDEO_CHAIN_FALLING_MG)
        self.assertEqual(res["video_rest_mg"], VIDEO_CHAIN_REST_MG)
        self.assertFalse(res["model_reproduces_video_1_59"])
        self.assertAlmostEqual(res["closed_peak_scale_mass_kg"], 3.0, places=12)
        self.assertAlmostEqual(res["closed_rest_scale_mass_kg"], 1.0, places=12)
        self.assertAlmostEqual(res["discrete_peak_scale_mass_kg"], 3.0, delta=1e-2)
        self.assertAlmostEqual(res["discrete_mean_scale_mass_kg"], 1.0, delta=1e-3)
        self.assertNotAlmostEqual(res["discrete_peak_scale_mass_kg"], 1.59, places=2)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            observe_five_magic_experiments(mass_kg=0.0)
        with self.assertRaises(ValueError):
            observe_five_magic_experiments(steps=2)
        with self.assertRaises(ValueError):
            observe_five_magic_experiments(sample_count=1)

    def test_spatial_record_is_chain_samples(self) -> None:
        spatial = chain_spatial_record(observations())
        self.assertEqual(spatial["elements"][0]["name"], "scale_mass")
        self.assertGreaterEqual(len(spatial["elements"][0]["points"]), 3)


class FiveMagicExperimentsDocsTests(unittest.TestCase):
    def test_lesson_has_five_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 5)
        records = five_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = five_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = five_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = five_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = falling_vs_rest_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = five_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("1.59 Mg", source)
        self.assertIn("falling_chain_sim", source)
        self.assertIn("Illustrative models", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.five_magic_experiments import rich_markdown, template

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
        from scripts.five_magic_experiments import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
