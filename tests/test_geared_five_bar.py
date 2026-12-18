"""Acceptance and still-projection checks for geared five-bar."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.geared_five_bar_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.geared_five_bar_sim import simulate_geared_five_bar
from scripts.geared_five_bar import DOC, observations, template


class GearedFiveBarSimTests(unittest.TestCase):
    def test_ssis_vendor_line_narrower(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_geared_five_bar",
            root / "vendor/ssis_geared_five_bar_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_geared_five_bar_reference.py",
        )
        line = ref.sample_path(slipped_teeth=0.0)
        eight = ref.sample_path(slipped_teeth=8.0)
        self.assertLess(line["max_abs_x_m"], eight["max_abs_x_m"])

    def test_discrete_phases(self) -> None:
        res = simulate_geared_five_bar()
        self.assertTrue(res["line_narrower"])
        self.assertLess(res["phases"]["0"]["max_abs_x_m"], res["phases"]["8"]["max_abs_x_m"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_geared_five_bar(samples=2)
        with self.assertRaises(ValueError):
            simulate_geared_five_bar(teeth=4)


class GearedFiveBarDocsTests(unittest.TestCase):
    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        lesson = lesson_records()
        self.assertEqual(list(lesson[0]), ["frames"])
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        blob = str(board) + str(lesson) + str(frames) + str(duel)
        self.assertNotIn("gif-series", blob)

    def test_template(self) -> None:
        text = template()
        self.assertIn("五節", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertNotIn("gif-series", text)
        DOC.write_text(text, encoding="utf-8")
        self.assertTrue(DOC.exists())


if __name__ == "__main__":
    unittest.main()
