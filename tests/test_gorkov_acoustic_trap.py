"""Acceptance and still-projection checks for Gor'kov acoustic traps."""

from __future__ import annotations

import json, unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.gorkov_acoustic_trap_guide import (
    trap_compare,
    trap_lesson_records,
    trap_numeric_frames,
    trap_stages_board,
)
from fluidlib.gorkov_acoustic_trap_sim import simulate_gorkov_trap_axis
from scripts.gorkov_acoustic_trap import DOC, observations, template


class GorkovTrapSimTests(unittest.TestCase):
    def test_ssis_vendor_trap_axis(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_gorkov_acoustic_trap",
            root / "vendor/ssis_gorkov_acoustic_trap_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_gorkov_acoustic_trap_reference.py",
        )
        row = ref.trap_axis_sample()
        self.assertLess(abs(row["trap_force_z_n"]), 1e-9)
        self.assertLess(row["restoring_product"], 0.0)
        self.assertTrue(row["trap_deeper_than_antinode"])

    def test_discrete_trap_minimum(self) -> None:
        res = simulate_gorkov_trap_axis()
        self.assertGreater(res["curvature_at_trap"], 0.0)
        self.assertLess(res["restoring_product"], 0.0)
        self.assertTrue(res["trap_deeper_than_antinode"])
        self.assertAlmostEqual(res["trap_z_m"] / res["wavelength_m"], 0.25, places=6)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_gorkov_trap_axis(samples=3)
        with self.assertRaises(ValueError):
            simulate_gorkov_trap_axis(freq_hz=-1.0)
        with self.assertRaises(ValueError):
            simulate_gorkov_trap_axis(radius_m=0.0)


class GorkovTrapDocsTests(unittest.TestCase):
    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = trap_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        lesson = trap_lesson_records()
        self.assertEqual(list(lesson[0]), ["frames"])
        frames = trap_numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = trap_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        blob = str(board) + str(lesson) + str(frames) + str(duel)
        self.assertNotIn("gif-series", blob)

    def test_template_mentions_ssis(self) -> None:
        text = template()
        self.assertIn("Gor'kov", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertNotIn("gif-series", text)
        source = DOC.read_text(encoding="utf-8")
        self.assertIn("## 静止投影", source)
        self.assertIn("## 再現手順", source)
        self.assertIn("```toon", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.gorkov_acoustic_trap import rich_markdown, template

        text = rich_markdown(toon=json)
        base, reproduction = template().split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.gorkov_acoustic_trap import rich_markdown

        self.assertEqual(rich_markdown(toon=toon), DOC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
