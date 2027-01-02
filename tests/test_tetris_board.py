"""Acceptance and still-projection checks for Tetris-style board."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.tetris_board_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.tetris_board_sim import (
    PLAYBACK_SCRIPT,
    record_tetris_playback,
    rotate_cw,
    simulate_tetris_board,
    SHAPES,
)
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

    def test_playback_record_falls_locks_and_clears(self) -> None:
        trace = record_tetris_playback()
        self.assertEqual(trace["schema"], "tetris-board/v1")
        self.assertTrue(trace["conservation_ok"])
        self.assertGreaterEqual(trace["lines_cleared"], 1)
        self.assertEqual(trace["occupied"], trace["cells_placed"] - trace["cells_removed"])
        phases = [frame["phase"] for frame in trace["frames"]]
        self.assertEqual(phases[0], "spawn")
        self.assertIn("fall", phases)
        self.assertIn("lock", phases)
        self.assertIn("clear", phases)
        # The falling piece moves down one row between spawn and the next frame.
        first, second = trace["frames"][0], trace["frames"][1]
        self.assertEqual(second["phase"], "fall")
        self.assertEqual(
            sorted((r + 1, c) for r, c in first["active"]),
            sorted((r, c) for r, c in second["active"]),
        )
        locked = next(frame for frame in trace["frames"] if frame["phase"] == "lock")
        self.assertEqual(locked["active"], [])
        self.assertGreater(locked["t_lock_s"], 0.0)
        root = Path(__file__).resolve().parents[1]
        before = DOC.read_bytes()
        command = [sys.executable, "-B", "-m", "scripts.tetris_board", "--playback-json"]
        completed = subprocess.run(command, cwd=root, capture_output=True, check=True)
        self.assertEqual(completed.stdout, (json.dumps(trace, ensure_ascii=False, separators=(",", ":")) + "\n").encode())
        self.assertEqual(json.loads(completed.stdout), trace)
        self.assertEqual(DOC.read_bytes(), before)
        refused = subprocess.run([*command, "--init"], cwd=root, capture_output=True)
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(DOC.read_bytes(), before)
        self.assertFalse((root / "tetris_board_ffss.py").exists())
        saved = json.loads((Path(__file__).resolve().parents[1] / "docs/tetris-board-trace.json").read_text(encoding="utf-8"))
        self.assertEqual(saved, trace)

    def test_playback_rejects_a_piece_past_the_wall(self) -> None:
        with self.assertRaises(ValueError):
            record_tetris_playback(script=(("I", 0, 6),))
        with self.assertRaises(ValueError):
            record_tetris_playback(script=())
        self.assertEqual(len(PLAYBACK_SCRIPT), 8)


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

    def test_template_stdout_mode_never_rewrites_the_document(self) -> None:
        from contextlib import redirect_stdout
        from io import StringIO
        from tempfile import TemporaryDirectory
        from fluidlib.timeline import template_doc_main

        with TemporaryDirectory() as directory:
            path = Path(directory) / "example.md"
            opts = {"--record": (lambda: "record\n", "record")}
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(template_doc_main(path, lambda: "base", lambda: "rich", "example",
                                                   argv=["--record"], stdout_modes=opts), 0)
            self.assertEqual(out.getvalue(), "record\n")
            self.assertFalse(path.exists())
            self.assertEqual(template_doc_main(path, lambda: "base", lambda: "rich", "example", argv=[]), 0)
            self.assertEqual(path.read_text(), "base")
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(template_doc_main(path, lambda: "base", lambda: "rich", "example",
                                                   argv=["--rich-markdown"], stdout_modes=opts), 0)
            self.assertEqual(out.getvalue(), "rich")
            self.assertEqual(path.read_text(), "base")

    def test_template(self) -> None:
        text = template()
        self.assertIn("テトリス", text)
        self.assertIn("SciSeqInfSuites", text)
        self.assertNotIn("gif-series", text)
        DOC.write_text(text, encoding="utf-8")
        self.assertTrue(DOC.exists())


if __name__ == "__main__":
    unittest.main()
