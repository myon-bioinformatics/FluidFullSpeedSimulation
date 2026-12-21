"""Acceptance and still-projection checks for pickup-bed drag."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.pickup_bed_drag_guide import (
    bed_compare,
    bed_lesson_records,
    bed_numeric_frames,
    bed_stages_board,
)
from fluidlib.pickup_bed_drag_sim import simulate_pickup_bed_drag
from scripts.pickup_bed_drag import DOC, observations, template


class PickupBedDragSimTests(unittest.TestCase):
    def test_ssis_vendor_bands(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_pickup_bed_drag",
            root / "vendor/ssis_pickup_bed_drag_reference.py",
        )
        bands = ref.tweet_bands()
        self.assertGreater(bands["two_d_relative_delta"], bands["two_d_band_lo"])
        self.assertLess(bands["two_d_relative_delta"], bands["two_d_band_hi"])
        self.assertGreaterEqual(bands["three_d_relative_delta"], bands["three_d_band_lo"])
        self.assertLessEqual(bands["three_d_relative_delta"], bands["three_d_band_hi"])

    def test_open_bed_has_more_drag(self) -> None:
        res = simulate_pickup_bed_drag()
        self.assertGreater(res["cd_down"], res["cd_up"])
        self.assertGreater(res["relative_delta_cd"], 0.05)
        self.assertGreater(res["closed_relative_delta_2d"], res["closed_relative_delta_3d"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_pickup_bed_drag(n_cells=2)
        with self.assertRaises(ValueError):
            simulate_pickup_bed_drag(u_inf_mps=-1.0)


class PickupBedDragDocsTests(unittest.TestCase):
    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = bed_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertIn("2D 25–45%", str(board))
        grid = f"{res['relative_delta_cd']:.6f}"
        self.assertIn(f"ΔCd/Cd  {grid}", str(bed_numeric_frames(res)))
        self.assertIn(f"| 格子の相対 ΔCd（符号確認） | {grid} |", template())
        lesson = bed_lesson_records()
        self.assertEqual(list(lesson[0]), ["frames"])
        frames = bed_numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = bed_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        self.assertNotIn("gif-series", str(board) + str(duel))

    def test_template_mentions_bands(self) -> None:
        text = template()
        self.assertIn("ΔCd", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))


    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.pickup_bed_drag import rich_markdown, template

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
        from scripts.pickup_bed_drag import rich_markdown

        self.assertEqual(rich_markdown(toon=toon), DOC.read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
