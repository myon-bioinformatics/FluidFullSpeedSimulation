"""Acceptance and still-projection checks for Tetris-style board."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.tetris_board_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.tetris_board_sim import rotate_cw, simulate_tetris_board, SHAPES
from scripts.tetris_board import DOC, observations, template


class TetrisBoardSimTests(unittest.TestCase):
    def test_ssis_vendor_lock_time(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_tetris_piece_gravity",
            root / "vendor/ssis_tetris_piece_gravity_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_tetris_piece_gravity_reference.py",
        )
        row = ref.time_to_lock(y0_m=0.0, lock_height_m=10.0)
        self.assertGreater(row["time_to_lock_s"], 0.0)
        locked = ref.free_fall_center(row["time_to_lock_s"], lock_height_m=10.0)
        self.assertEqual(locked["vy_mps"], 0.0)
        self.assertEqual(locked["locked"], 1.0)

    def test_c4_preserves_four_cells(self) -> None:
        for name, cells in SHAPES.items():
            once = rotate_cw(cells)
            self.assertEqual(len(once), 4, name)
            four = rotate_cw(rotate_cw(rotate_cw(rotate_cw(cells))))
            self.assertEqual(set(four), set(cells), name)

    def test_conservation(self) -> None:
        res = simulate_tetris_board()
        self.assertTrue(res["conservation_ok"])
        self.assertEqual(res["occupied"], res["cells_placed"] - res["cells_removed"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_tetris_board(width=2)
        with self.assertRaises(ValueError):
            simulate_tetris_board(script=("X",))


class TetrisBoardDocsTests(unittest.TestCase):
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
        self.assertIn("テトリス", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertNotIn("gif-series", text)
        DOC.write_text(text, encoding="utf-8")
        self.assertTrue(DOC.exists())


if __name__ == "__main__":
    unittest.main()
