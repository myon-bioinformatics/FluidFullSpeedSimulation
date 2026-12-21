"""Acceptance and still-projection checks for Lagrangian disk-in-bowl."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.lagrangian_disk_bowl_guide import (
    disk_lesson_records,
    disk_numeric_frames,
    disk_stages_board,
)
from fluidlib.lagrangian_disk_bowl_sim import simulate_lagrangian_disk_bowl
from scripts.lagrangian_disk_bowl import DOC, observations, template


class LagrangianDiskBowlSimTests(unittest.TestCase):
    def test_ssis_vendor_modal_residuals(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_lagrangian_disk_bowl",
            root / "vendor/ssis_lagrangian_disk_bowl_reference.py",
        )
        row = ref.manufactured_modal_state(0.1)
        self.assertLess(abs(row["el_x_residual"]), 1e-9)
        self.assertLess(abs(row["el_phi_residual"]), 1e-9)

    def test_energy_and_modal_agreement(self) -> None:
        res = simulate_lagrangian_disk_bowl(duration_s=1.0, steps=4000, sample_count=4)
        self.assertLess(res["max_energy_error_j"], 5e-4)
        # Small-amplitude nonlinear vs linear modal: stay within a few mm / few mrad.
        self.assertLess(res["modal_x_error"], 5e-3)
        self.assertLess(res["modal_phi_error"], 5e-2)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_lagrangian_disk_bowl(duration_s=-1.0)
        with self.assertRaises(ValueError):
            simulate_lagrangian_disk_bowl(bowl_mass_kg=0.0)
        with self.assertRaises(ValueError):
            simulate_lagrangian_disk_bowl(steps=0)


class LagrangianDiskBowlDocsTests(unittest.TestCase):
    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = disk_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        lesson = disk_lesson_records()
        self.assertEqual(list(lesson[0]), ["frames"])
        frames = disk_numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        drift = f"{res['max_energy_error_j']:.6e}"
        self.assertGreater(res["max_energy_error_j"], 0)
        self.assertIn("max|ΔE|  0.0", str(frames))
        self.assertIn(f"max|ΔE|  {drift}", str(frames))
        self.assertIn(f"{drift} J", template())
        self.assertNotIn("gif-series", str(board) + str(lesson))

    def test_template_mentions_aoi_ssis(self) -> None:
        text = template()
        self.assertIn("SciSeqInfSuites", text)
        self.assertIn("Aoi", text)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))


    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.lagrangian_disk_bowl import rich_markdown, template

        text = rich_markdown(toon=json)
        base, reproduction = template().split("## 再現手順", 1)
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
        from scripts.lagrangian_disk_bowl import rich_markdown

        self.assertEqual(rich_markdown(toon=toon), DOC.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
