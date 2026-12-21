"""Kinematic acceptance and still-projection checks for classical mechanisms."""

import math
import json
import unittest

from fluidlib.classical_mechanisms_guide import (
    MECHANISM_CARDS,
    mechanism_phase_frames,
    mechanisms_board,
    mechanisms_layout_compare,
)
from fluidlib.classical_mechanisms_sim import (
    balance_rider,
    governor_sleeve,
    sector_rack,
    simulate_classical_mechanisms,
    treadle_flywheel,
)
from scripts.classical_mechanisms import DOC, observations


class ClassicalMechanismsSimTests(unittest.TestCase):
    def test_governor_sleeve_rises_as_balls_swing_out(self) -> None:
        closed = governor_sleeve(0.1)
        opened = governor_sleeve(0.9)
        self.assertLess(closed["ball_radius_m"], opened["ball_radius_m"])
        self.assertLess(closed["sleeve_height_m"], opened["sleeve_height_m"])
        with self.assertRaises(ValueError):
            governor_sleeve(-0.1)
        with self.assertRaises(ValueError):
            governor_sleeve(math.pi)

    def test_sector_rack_ends_opposite(self) -> None:
        left = sector_rack(-math.pi / 2)
        right = sector_rack(math.pi / 2)
        self.assertLess(left["rack_m"], 0.0)
        self.assertGreater(right["rack_m"], 0.0)
        self.assertAlmostEqual(left["rack_m"], -right["rack_m"], places=12)

    def test_treadle_and_balance(self) -> None:
        down = treadle_flywheel(-0.3)
        up = treadle_flywheel(0.3)
        self.assertLess(down["crank_rad"], 0.0)
        self.assertGreater(up["crank_rad"], 0.0)
        light = balance_rider(0.5)
        heavy = balance_rider(2.0)
        self.assertLess(light["rider_arm_m"], heavy["rider_arm_m"])
        self.assertAlmostEqual(light["moment_n_m"], 0.5 * 0.2, places=12)
        with self.assertRaises(ValueError):
            treadle_flywheel(1.2)
        with self.assertRaises(ValueError):
            balance_rider(0.0)

    def test_simulate_exposes_four_mechanism_pose_pairs(self) -> None:
        poses = simulate_classical_mechanisms()
        self.assertEqual(set(poses), {"governor", "sector_rack", "treadle", "balance"})
        for name, pair in poses.items():
            self.assertEqual(len(pair), 2, name)


class ClassicalMechanismsDocsTests(unittest.TestCase):
    def test_board_is_four_card_grid(self) -> None:
        self.assertEqual(len(MECHANISM_CARDS), 4)
        board = mechanisms_board()
        self.assertEqual(list(board[0]), ["card-board"])
        panel = board[0]["card-board"]
        self.assertEqual(panel["columns"], 2)
        self.assertEqual(len(panel["cards"]), 4)
        self.assertTrue(panel["numbered"])

    def test_layout_compare_keeps_grid_and_rows(self) -> None:
        layouts = mechanisms_layout_compare()
        self.assertEqual([set(item) for item in layouts], [{"card-board"}, {"card-board"}])
        self.assertEqual(layouts[0]["card-board"]["layout"], "grid")
        self.assertEqual(layouts[1]["card-board"]["layout"], "rows")

    def test_phase_frames_cover_each_mechanism(self) -> None:
        packs = mechanism_phase_frames(observations())
        self.assertEqual(len(packs), 4)
        for pack in packs:
            self.assertEqual(list(pack), ["frames"])
            self.assertTrue(pack["frames"].get("guide"))
            self.assertEqual(len(pack["frames"]["frames"]), 2)

    def test_published_markdown(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertIn("古典機構", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("交叉臂离心调速器", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.classical_mechanisms import rich_markdown, template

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
        from scripts.classical_mechanisms import rich_markdown

        text = rich_markdown(toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("card-board", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
