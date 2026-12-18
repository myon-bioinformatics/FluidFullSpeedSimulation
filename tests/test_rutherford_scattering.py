"""Acceptance and still-projection checks for Rutherford scattering."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.rutherford_scattering_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.rutherford_scattering_sim import simulate_rutherford_scatter
from scripts.rutherford_scattering import DOC, observations, template


class RutherfordSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_rutherford_scattering",
            root / "vendor/ssis_rutherford_scattering_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_rutherford_scattering_reference.py",
        )
        row = ref.forward_dominance()
        self.assertTrue(row["mostly_forward"])
        self.assertGreater(row["forward_over_backward_yield"], 1.0)

    def test_discrete_forward(self) -> None:
        res = simulate_rutherford_scatter()
        self.assertTrue(res["forward_dominant"])
        self.assertTrue(res["mostly_forward"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_rutherford_scatter(samples=2)
        with self.assertRaises(ValueError):
            simulate_rutherford_scatter(b_min_m=-1.0)
        with self.assertRaises(ValueError):
            simulate_rutherford_scatter(b_min_m=1.0, b_max_m=0.5)


class RutherfordDocsTests(unittest.TestCase):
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
        self.assertIn("Rutherford", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertNotIn("gif-series", text)
        DOC.write_text(text, encoding="utf-8")
        self.assertTrue(DOC.exists())


if __name__ == "__main__":
    unittest.main()
