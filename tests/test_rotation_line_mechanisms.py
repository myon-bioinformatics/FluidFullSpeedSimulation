"""Kinematic acceptance and still-projection checks for rotation→line mechanisms."""

import math
import json
import unittest

from fluidlib.rotation_line_mechanisms_guide import (
    MECHANISM_CARDS,
    mechanism_phase_frames,
    mechanisms_board,
    mechanisms_layout_compare,
)
from fluidlib.rotation_line_mechanisms_sim import (
    cardan_diameter_error,
    cardan_rim_point,
    hoeken_coupler,
    oldham_mid_disc,
    scissor_height,
    simulate_rotation_line_mechanisms,
)
from scripts.rotation_line_mechanisms import DOC, observations


class RotationLineSimTests(unittest.TestCase):
    def test_oldham_is_one_to_one(self) -> None:
        pose = oldham_mid_disc(1.2)
        self.assertAlmostEqual(pose["crank_rad"], pose["output_rad"], places=12)
        self.assertAlmostEqual(pose["speed_ratio"], 1.0, places=12)
        self.assertAlmostEqual(pose["mid_radius_m"], 0.025, places=12)

    def test_scissor_rises_with_open_angle(self) -> None:
        low = scissor_height(0.2)
        high = scissor_height(0.9)
        self.assertLess(low["height_m"], high["height_m"])
        with self.assertRaises(ValueError):
            scissor_height(0.0)
        with self.assertRaises(ValueError):
            scissor_height(math.pi / 2)

    def test_hoeken_reachable_window(self) -> None:
        neg = hoeken_coupler(-0.4)
        pos = hoeken_coupler(0.4)
        # Open-assembly mid-coupler: x decreases as crank advances through 0.
        self.assertGreater(neg["coupler_x_m"], pos["coupler_x_m"])
        with self.assertRaises(ValueError):
            hoeken_coupler(0.0, crank_m=10.0)

    def test_cardan_stays_on_diameter(self) -> None:
        self.assertLess(cardan_diameter_error(samples=128), 1e-12)
        tip = cardan_rim_point(0.0)
        self.assertAlmostEqual(tip["y_m"], 0.0, places=12)
        self.assertAlmostEqual(tip["x_m"], 1.0, places=12)

    def test_simulate_exposes_four_pairs(self) -> None:
        poses = simulate_rotation_line_mechanisms()
        self.assertEqual(set(poses), {"oldham", "scissor", "hoeken", "cardan"})
        for name, pair in poses.items():
            self.assertEqual(len(pair), 2, name)


class RotationLineDocsTests(unittest.TestCase):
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
        self.assertIn("回転だけで直線", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("卡丹圆线机构", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.rotation_line_mechanisms import rich_markdown, template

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
        from scripts.rotation_line_mechanisms import rich_markdown

        text = rich_markdown(toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("card-board", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
