"""Acceptance and still-projection checks for the taut-string impulse."""

import json
import unittest
from pathlib import Path

from fluidlib.taut_string_guide import (
    TAUT_STRING_STEPS,
    numeric_frames,
    restitution_compare,
    taut_string_lesson_records,
    taut_string_stages_board,
)
from fluidlib.taut_string_sim import (
    _ssis,
    after_spatial_record,
    before_spatial_record,
    simulate_taut_string,
)
from scripts.taut_string import DOC, observations, report


class TautStringSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_taut_string_reference.py",
        )
        hit = ref.taut_impulse_via_collision(2.0, 0.0, mass1=1.0, mass2=3.0)
        self.assertAlmostEqual(hit["u1"], -1.0, places=12)
        self.assertAlmostEqual(hit["u2"], 1.0, places=12)
        self.assertTrue(ref.string_slacks_after(hit["u1"], hit["u2"]))

    def test_conservation_exam_speeds_and_slack(self) -> None:
        res = simulate_taut_string(sample_count=5)
        self.assertAlmostEqual(res["u1_mps"], -1.0, places=12)
        self.assertAlmostEqual(res["u2_mps"], 1.0, places=12)
        self.assertLess(res["u1_error"], 1e-12)
        self.assertLess(res["u2_error"], 1e-12)
        self.assertLess(res["momentum_error"], 1e-12)
        self.assertLess(res["kinetic_energy_error"], 1e-12)
        self.assertLess(res["com_error"], 1e-12)
        self.assertLess(res["exam_u1_error"], 1e-12)
        self.assertLess(res["exam_u2_error"], 1e-12)
        self.assertAlmostEqual(res["before"]["com_velocity_mps"], 0.5, places=12)
        self.assertTrue(res["slack_after"])
        self.assertTrue(res["path"][0]["slack"])
        self.assertTrue(res["path"][res["taut_index"]]["taut"])
        self.assertEqual(len(res["samples"]), 5)
        for row in res["samples"]:
            self.assertIn(row["step"], range(res["n_steps"] + 1))
        self.assertGreater(res["inelastic_ke_loss_j"], 0.0)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_taut_string(v1_mps=0.0, v2_mps=0.0)
        with self.assertRaises(ValueError):
            simulate_taut_string(mass1_kg=0.0)
        with self.assertRaises(ValueError):
            simulate_taut_string(steps_before=0)
        with self.assertRaises(ValueError):
            simulate_taut_string(dt_s=-0.1)

    def test_spatial_records(self) -> None:
        res = observations()
        before = before_spatial_record(res)
        after = after_spatial_record(res)
        self.assertEqual(
            [el["name"] for el in before["elements"]],
            ["糸", "上球の速度", "下球の速度"],
        )
        self.assertEqual(before["anchors"]["上"][1], res["before"]["y1_m"])
        self.assertEqual(after["anchors"]["下"][1], res["after"]["y2_m"])
        self.assertNotEqual(before["elements"][1]["points"][1][1], after["elements"][1]["points"][1][1])


class TautStringDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(TAUT_STRING_STEPS), 4)
        records = taut_string_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 4)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = taut_string_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 4)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = restitution_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        blob = str(board) + str(frames) + str(duel)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("糸がピンと張った瞬間", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("`< 1e-12`", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.taut_string import rich_markdown, template

        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(), res).split("## 再現手順", 1)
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
        from scripts.taut_string import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
