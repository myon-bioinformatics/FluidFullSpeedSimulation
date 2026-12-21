"""Acceptance and still-projection checks for the spherical area element."""

import math
import json
import unittest
from pathlib import Path

from fluidlib.sphere_area_element_guide import (
    LESSON_STEPS,
    discrete_vs_closed_compare,
    sphere_label_bento,
    sphere_lesson_records,
    sphere_stages_board,
    sphere_table_frames,
)
from fluidlib.sphere_area_element_sim import discrete_sphere_area, polar_band_spatial_record
from fluidlib.ssis_fresnel_afir_bind import load_sphere_reference
from scripts.sphere_area_element import DOC, observations, report


class SphereAreaElementSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_sphere_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_sphere_surface_element_reference.py",
        )
        self.assertAlmostEqual(ref.sphere_surface_area(1.0), 4.0 * math.pi, places=12)
        patch = ref.spherical_area_element(1.0, math.pi / 2.0, 0.1, 0.2)
        self.assertAlmostEqual(patch["area_element"], 0.02, places=12)

    def test_discrete_area_approaches_closed_form(self) -> None:
        res = discrete_sphere_area(radius=1.0)
        self.assertTrue(res["area_accepted"])
        self.assertLess(res["rel_area_err"], 2e-3)
        self.assertAlmostEqual(res["closed_form_area"], 4.0 * math.pi, places=12)
        self.assertFalse(res["animation_played"])
        self.assertIn("r dθ", res["printed_sides"])
        other = discrete_sphere_area(radius=2.0)
        self.assertTrue(other["area_accepted"])
        self.assertAlmostEqual(other["closed_form_area"], 16.0 * math.pi, places=12)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            discrete_sphere_area(radius=0.0)
        with self.assertRaises(ValueError):
            discrete_sphere_area(n_theta=2)

    def test_spatial_record_is_polar_bands(self) -> None:
        spatial = polar_band_spatial_record(observations())
        self.assertEqual(spatial["elements"][0]["name"], "band_area")
        self.assertEqual(len(spatial["elements"][0]["points"]), 36)


class SphereAreaElementDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = sphere_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = sphere_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = sphere_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = sphere_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = discrete_vs_closed_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = sphere_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("r dθ", source)
        self.assertIn("4 π r²", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.sphere_area_element import rich_markdown, template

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
        from scripts.sphere_area_element import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
