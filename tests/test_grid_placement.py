"""Sparse placement mechanics; no chess rules, timer, geometry assets or renderer."""
import json
import unittest

from fluidlib import load_cli_args
from fluidlib.grid_placement import Placement, PlacementBoard, cells_fit, rotate_cw
from fluidlib.tetris_board_sim import SHAPES, record_tetris_playback
from pathlib import Path


class GridPlacementTests(unittest.TestCase):
    def setUp(self):
        types = ("rook", "knight", "bishop", "queen", "king", "pawn")
        layout = ("rook", "knight", "bishop", "queen", "king", "bishop", "knight", "rook")
        rows = tuple(Placement(f"{side}-{row}-{col}", name, row, col, variant=side)
                     for side, back, pawn in (("white", 0, 1), ("black", 7, 6))
                     for row, labels in ((back, layout), (pawn, ("pawn",) * 8))
                     for col, name in enumerate(labels))
        self.board = PlacementBoard(8, 8, tuple((name, ((0, 0),)) for name in types), rows)

    def test_shared_templates_instances_and_record(self):
        self.assertEqual(len(self.board.templates), 6)
        self.assertEqual(len(self.board.occupancy()), 32)
        self.assertEqual(len(self.board.placements), 32)
        record = self.board.record()
        self.assertNotIn("occupancy", record)
        self.assertEqual(PlacementBoard.from_record(json.loads(json.dumps(record))), self.board)
        codec = load_cli_args().load_vendored("fluidfullspeedsimulation_json_structure", Path(__file__).resolve().parents[1] / "vendor/json_structure.py")
        self.assertEqual(PlacementBoard.from_record(codec.parse_toon(codec.dump_toon(record))), self.board)
        occupancy = self.board.occupancy()
        occupancy.clear()
        self.assertEqual(len(self.board.occupancy()), 32)

    def test_manual_move_and_explicit_remove_not_capture(self):
        before = self.board
        moved = before.move("white-1-0", 2, 0)
        self.assertEqual(moved.occupancy()[(2, 0)], "white-1-0")
        self.assertIs(moved.templates, before.templates)
        self.assertIs(moved.placements[0], before.placements[0])
        self.assertNotIn((2, 0), before.occupancy())
        self.assertEqual(moved.move("white-1-0", 1, 0), before)
        for args in (("white-1-0", 7, 0), ("white-1-0", -1, 0),
                     ("white-1-0", 8, 0), ("white-1-0", 2, 0, 4),
                     ("white-1-0", True, 0), ("unknown", 2, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                before.move(*args)
        removed = before.remove("black-7-0")
        self.assertEqual(len(removed.occupancy()), 31)
        self.assertEqual(removed.place(before.placements[16]).occupancy(), before.occupancy())
        self.assertEqual(len(before.occupancy()), 32)
        with self.assertRaises(ValueError):
            before.place(before.placements[0])
        with self.assertRaises(ValueError):
            before.remove("unknown")

    def test_atomic_explicit_swap_and_replacement(self):
        before = self.board
        first, second = "white-1-0", "black-7-0"
        swapped = before.swap(first, second)
        self.assertEqual(swapped.occupancy()[(7, 0)], first)
        self.assertEqual(swapped.occupancy()[(1, 0)], second)
        self.assertEqual(swapped.swap(first, second), before)
        replaced = before.replace_at(first, second)
        self.assertEqual(replaced.occupancy()[(7, 0)], first)
        self.assertEqual(len(replaced.placements), 31)
        self.assertEqual(len(before.occupancy()), 32)
        self.assertEqual(next(p.variant for p in replaced.placements if p.id == first), "white")
        for a, b in ((first, first), (first, "missing"), ("missing", second)):
            with self.subTest(a=a, b=b):
                with self.assertRaises(ValueError):
                    before.swap(a, b)
                with self.assertRaises(ValueError):
                    before.replace_at(a, b)

    def test_furniture_rotation_and_boundaries(self):
        table = ((0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2))
        board = PlacementBoard(8, 8, (("table", table), ("chair", ((0, 0),))),
                               (Placement("t", "table", 1, 1), Placement("c", "chair", 4, 1)))
        rotated = board.move("t", 1, 1, 1)
        self.assertEqual(len(rotated.occupancy()), 7)
        self.assertEqual(rotated.occupancy()[(3, 2)], "t")
        self.assertEqual(rotated.move("t", 1, 1, 0), board)
        for args in (("t", 3, 1, 0), ("t", 6, 6, 1), ("c", 1, 1, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                board.move(*args)
        blocked = PlacementBoard(8, 8, board.templates, (Placement("t", "table", 1, 1), Placement("c", "chair", 7, 7)))
        with self.assertRaises(ValueError):
            blocked.swap("t", "c")
        with self.assertRaises(ValueError):
            blocked.replace_at("t", "c")
        self.assertEqual(len(blocked.occupancy()), 7)
        for cells in SHAPES.values():
            rotated = cells
            for _ in range(4):
                rotated = rotate_cw(rotated)
            self.assertEqual(set(rotated), set(cells))

    def test_invalid_records_and_immutable_template_input(self):
        for bad in ((), ((0, 0), (0, 0)), ((1, 1),), ((True, 0),), ((0, -1),)):
            with self.subTest(cells=bad), self.assertRaises(ValueError):
                PlacementBoard(8, 8, (("x", bad),))
        with self.assertRaises(ValueError):
            PlacementBoard(8, 8, (("x", ((0, 0),)), ("x", ((0, 0),))))
        with self.assertRaises(ValueError):
            PlacementBoard(8, 8, (("x", ((0, 0),)),), (Placement("a", "y", 0, 0),))
        raw = self.board.record()
        before = self.board
        loaded = PlacementBoard.from_record(raw)
        raw["templates"][0]["cells"][0][0] = 99
        self.assertEqual(loaded, before)
        invalid = ({}, dict(before.record(), width=True), dict(before.record(), placements={}),
                   dict(before.record(), unknown="x"),
                   dict(before.record(), placements=[dict(before.record()["placements"][0], row=1.5)]),
                   dict(before.record(), placements=[dict(before.record()["placements"][0], template="missing")]),
                   dict(before.record(), placements=[before.record()["placements"][0]] * 2),
                   dict(before.record(), templates=[{"id": "x", "cells": [[0, 0], [0, 0]]}]))
        codec = load_cli_args().load_vendored("fluidfullspeedsimulation_json_structure", Path(__file__).resolve().parents[1] / "vendor/json_structure.py")
        for record in invalid:
            with self.assertRaises(ValueError):
                PlacementBoard.from_record(record)
            with self.subTest(toon_record=record), self.assertRaises(ValueError):
                PlacementBoard.from_record(codec.parse_toon(codec.dump_toon(record)))
        with self.assertRaises(ValueError):
            codec.parse_toon("placements[2]{id}:\n  x\n")

    def test_tetris_uses_same_fit_and_preserves_official_trace(self):
        self.assertTrue(cells_fit(((0, 0),), 0, 0, 1, 1, lambda cell: False))
        self.assertFalse(cells_fit(((0, 0),), -1, 0, 1, 1, lambda cell: False))
        self.assertFalse(cells_fit(((0, 0),), 0, 0, 1, 1, lambda cell: True))
        saved = json.loads((Path(__file__).resolve().parents[1] / "docs/tetris-board-trace.json").read_text())
        self.assertEqual(record_tetris_playback(), saved)


if __name__ == "__main__":
    unittest.main()
