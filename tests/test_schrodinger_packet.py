"""Acceptance and still-projection checks for the free Schrödinger packet."""

import json
import unittest
from pathlib import Path

from fluidlib.klein_gordon_packet_sim import simulate_klein_gordon_packet
from fluidlib.schrodinger_packet_guide import (
    LESSON_STEPS,
    packet_label_bento,
    packet_lesson_records,
    packet_stages_board,
    packet_table_frames,
    start_vs_late_compare,
)
from fluidlib.schrodinger_packet_sim import (
    density_spatial_record,
    simulate_schrodinger_packet,
)
from fluidlib.ssis_fresnel_afir_bind import load_schrodinger_reference
from scripts.schrodinger_packet import DOC, observations, report


class SchrodingerPacketSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_schrodinger_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_schrodinger_free_packet_reference.py",
        )
        facts = ref.schrodinger_packet_display_facts()
        self.assertEqual(facts["sigma_start_label"], 0.80)
        self.assertEqual(facts["sigma_end_label"], 1.38)
        self.assertFalse(facts["polyrhythm_is_physics_input"])
        self.assertFalse(facts["klein_gordon_overloaded"])

    def test_discrete_norm_and_width_growth(self) -> None:
        res = simulate_schrodinger_packet()
        self.assertTrue(res["start_norm_near_one"])
        self.assertTrue(res["end_norm_near_one"])
        self.assertTrue(res["width_grew"])
        self.assertEqual(res["hbar"], 1.0)
        self.assertEqual(res["mass"], 1.0)
        self.assertEqual(res["x_axis_min"], -10.5)
        self.assertEqual(res["x_axis_max"], 10.5)
        self.assertEqual(res["video_sigma_start_label"], 0.80)
        self.assertEqual(res["video_sigma_end_label"], 1.38)
        self.assertFalse(res["sigma_labels_are_fitted_simulation"])
        self.assertFalse(res["polyrhythm_is_physics_input"])
        self.assertFalse(res["klein_gordon_overloaded"])
        self.assertFalse(res["audio_engine_added"])
        self.assertEqual(res["late_time"], 2.4)
        self.assertNotEqual(res["end"]["discrete_width"], res["video_sigma_end_label"])
        kg = simulate_klein_gordon_packet(sample_count=0)
        self.assertIn("phase_velocity", kg)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_schrodinger_packet(n_x=2)
        with self.assertRaises(ValueError):
            simulate_schrodinger_packet(late_time=0.0)

    def test_spatial_records_are_density(self) -> None:
        res = observations()
        start = density_spatial_record(res["start"], title="始めの確率密度")
        end = density_spatial_record(res["end"], title="遅い確率密度")
        self.assertEqual(start["elements"][0]["name"], "rho")
        self.assertEqual(len(start["elements"][0]["points"]), 211)
        self.assertEqual(len(end["elements"][0]["points"]), 211)


class SchrodingerPacketDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = packet_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = packet_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = packet_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = packet_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = start_vs_late_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = packet_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("0.80", source)
        self.assertIn("1.38", source)
        self.assertIn("ポリリズム", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.schrodinger_packet import DOC, observations, report, rich_markdown, template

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
        from scripts.schrodinger_packet import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
