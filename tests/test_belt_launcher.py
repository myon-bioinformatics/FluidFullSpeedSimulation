"""Acceptance and still-projection checks for the finite belt launcher."""

import unittest
from pathlib import Path

from fluidlib.belt_launcher_guide import (
    LESSON_STEPS,
    belt_launcher_lesson_records,
    belt_launcher_stages_board,
    conservation_bento,
    finite_vs_infinite_compare,
    numeric_frames,
)
from fluidlib.belt_launcher_sim import (
    _ssis,
    belt_shot_spatial_record,
    remaining_spatial_record,
    simulate_belt_launcher,
)
from scripts.belt_launcher import DOC, RICH, observations, report


class BeltLauncherSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_belt_launcher_reference.py",
        )
        self.assertEqual(ref.DEFAULT_MAGAZINE, 30)
        self.assertAlmostEqual(
            ref.belt_speed_mps(2.0, sprocket_radius_m=0.016), 0.032, places=12
        )
        self.assertFalse(
            ref.feed_jam(feed_angle_deg=40.0, max_feed_angle_deg=40.0)
        )
        self.assertTrue(
            ref.feed_jam(feed_angle_deg=40.1, max_feed_angle_deg=40.0)
        )

    def test_conservation_delay_empty_and_jam(self) -> None:
        res = simulate_belt_launcher(sample_count=5)
        self.assertEqual(res["magazine"], 12)
        self.assertEqual(res["fired_final"], 12)
        self.assertEqual(res["remaining_final"], 0)
        self.assertEqual(res["max_conservation_error"], 0)
        self.assertLess(res["max_delay_residual_s"], 1e-12)
        self.assertLess(res["max_tick_delay_residual_s"], 1e-12)
        self.assertEqual(res["extra_shots_after_empty"], 0)
        self.assertTrue(res["infinite_falsified"])
        self.assertEqual(res["jam_fired_final"], 0)
        self.assertEqual(res["jam_remaining_final"], 12)
        self.assertEqual(res["jam_conservation_error"], 0)
        self.assertEqual(len(res["samples"]), 5)
        self.assertFalse(res["used_adapter"])
        for row in res["path"]:
            self.assertEqual(
                row["fired"] + row["remaining"] + row["jammed"], row["magazine"]
            )
        self.assertGreater(res["one_shot"]["closed_range_m"], 0.0)
        self.assertLess(res["one_shot"]["verlet_max_rel_energy_err"], 1e-3)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_belt_launcher(magazine=0)
        with self.assertRaises(ValueError):
            simulate_belt_launcher(omega_rad_s=0.0)
        with self.assertRaises(ValueError):
            simulate_belt_launcher(dt_s=0.3)
        with self.assertRaises(ValueError):
            simulate_belt_launcher(theta_deg=90.0)

    def test_spatial_records(self) -> None:
        res = observations()
        remaining = remaining_spatial_record(res)
        self.assertEqual(remaining["elements"][0]["name"], "remaining")
        self.assertEqual(len(remaining["elements"][0]["points"]), res["steps"] + 1)
        self.assertEqual(remaining["elements"][0]["points"][-1][1], 0.0)
        belt = belt_shot_spatial_record(res)
        self.assertEqual(belt["elements"][0]["name"], "belt vs shot")
        self.assertEqual(len(belt["elements"][0]["points"]), res["magazine"])
        self.assertIn("最終", belt["anchors"])


class BeltLauncherDocsTests(unittest.TestCase):
    def test_lesson_has_acceptance_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 5)
        records = belt_launcher_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 5)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = belt_launcher_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = finite_vs_infinite_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = conservation_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("無限連射", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("有限", source)

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        if not RICH.is_file():   # 📜 the codec now ships with Ironmate's json_structure; the reference is generated by hand
            self.skipTest(f"{RICH.name} not generated")
        from scripts.belt_launcher import rich_markdown

        text = rich_markdown(DOC.read_text(encoding="utf-8"), observations(), toon=toon)
        self.assertEqual(text, RICH.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
