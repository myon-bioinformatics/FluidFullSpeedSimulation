"""Acceptance and still-projection checks for Fresnel diffraction stills."""

import json
import unittest
from pathlib import Path

from fluidlib.fresnel_diffraction_guide import (
    LESSON_STEPS,
    fresnel_lesson_records,
    fresnel_residual_bento,
    fresnel_stages_board,
    fresnel_table_frames,
    sample_vs_closed_compare,
)
from fluidlib.fresnel_diffraction_sim import (
    VIDEO_FIRST_PEAK_LABEL,
    intensity_spatial_record,
    simulate_fresnel_diffraction,
)
from fluidlib.ssis_fresnel_afir_bind import load_fresnel_reference
from scripts.fresnel_diffraction import DOC, observations, report


class FresnelDiffractionSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_fresnel_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_fresnel_diffraction_reference.py",
        )
        self.assertAlmostEqual(ref.fresnel_knife_edge_intensity(0.0)["intensity"], 0.25, places=12)
        self.assertEqual(ref.VIDEO_FIRST_PEAK_LABEL, 1.37)

    def test_discrete_samples_match_closed_form(self) -> None:
        res = simulate_fresnel_diffraction()
        self.assertTrue(res["intensity_accepted"])
        self.assertLess(res["max_intensity_error"], res["intensity_tolerance"])
        self.assertTrue(res["shadow_edge_accepted"])
        self.assertAlmostEqual(res["shadow_edge_intensity"], 0.25, places=12)
        self.assertFalse(res["spiral_animated"])
        self.assertEqual(res["video_first_peak_label"], VIDEO_FIRST_PEAK_LABEL)
        self.assertTrue(res["peak_label_is_video_display"])
        self.assertTrue(res["peak_matches_video_digits"])
        for row in res["rows"]:
            self.assertAlmostEqual(row["sample_intensity"], row["closed_intensity"], places=12)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_fresnel_diffraction(t_samples=())
        with self.assertRaises(ValueError):
            simulate_fresnel_diffraction(t_samples=(float("nan"),))

    def test_spatial_record_is_intensity_curve(self) -> None:
        record = intensity_spatial_record(observations())
        self.assertEqual(record["elements"][0]["name"], "intensity")
        self.assertEqual(len(record["elements"][0]["points"]), 8)
        self.assertNotIn("spiral animation", str(record).lower())


class FresnelDiffractionDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = fresnel_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = fresnel_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = fresnel_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = fresnel_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = sample_vs_closed_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = fresnel_residual_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("1.37", source)
        self.assertIn("SSIS", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.fresnel_diffraction import rich_markdown, template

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
        from scripts.fresnel_diffraction import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
