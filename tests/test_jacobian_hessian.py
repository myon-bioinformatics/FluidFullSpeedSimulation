"""Acceptance and still-projection checks for Jacobian / Hessian / Newton."""

import json
import unittest

from fluidlib.jacobian_hessian_guide import (
    LESSON_STEPS,
    jacobian_hessian_lesson_records,
    jacobian_hessian_stages_board,
    newton_frames,
    newton_vs_descent_compare,
    printed_area_compare,
    printed_pair_frames,
)
from fluidlib.jacobian_hessian_sim import (
    descent_spatial_record,
    newton_spatial_record,
    simulate_jacobian_hessian,
)
from scripts.jacobian_hessian import DOC, observations, report


class JacobianHessianSimTests(unittest.TestCase):
    def test_fd_matches_analytic_and_hessian_is_jacobian(self) -> None:
        res = simulate_jacobian_hessian()
        self.assertEqual((res["fd_x"], res["fd_y"]), (1.2, 0.5))
        self.assertEqual(res["grad_step"], 1e-6)
        self.assertEqual(res["hess_step"], 1e-4)
        self.assertLess(res["grad_error"], 1e-8)
        self.assertLess(res["hess_error"], 1e-6)
        self.assertLess(res["hessian_vs_jacobian_error"], 1e-8)
        self.assertEqual(res["analytic_hessian"][0][1], -2.0)
        self.assertEqual(res["origin_hessian"], ((2.0, -2.0), (-2.0, 5.0)))

    def test_model_newton_three_steps_and_printed_pair(self) -> None:
        res = simulate_jacobian_hessian()
        self.assertEqual(res["model_start"], (1.6, 1.1))
        self.assertFalse(res["model_start_is_video_measurement"])
        self.assertTrue(res["newton_after_three_near_bottom"])
        self.assertLess(res["newton_after_three_grad_norm"], 1e-4)
        self.assertGreater(res["gd_path"][3]["grad_norm"], res["newton_after_three_grad_norm"])
        self.assertEqual(res["printed_pair_error"], 0.0)
        self.assertEqual(res["printed_h_at_p"], ((0.11, 0.15), (0.15, 0.15)))
        self.assertEqual(res["printed_saddle_lambda1"], -0.03)
        self.assertEqual(res["printed_saddle_lambda2"], 0.28)
        self.assertEqual(res["printed_det_j"], 0.40)
        self.assertEqual(res["printed_area_ratio"], 0.45)
        self.assertGreater(res["printed_det_vs_area_gap"], 0.0)
        self.assertEqual(res["printed_bowl_hessian"], ((4.0, -2.0), (-2.0, 5.0)))

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_jacobian_hessian(grad_step=0.0)
        with self.assertRaises(ValueError):
            simulate_jacobian_hessian(newton_steps=0)
        with self.assertRaises(ValueError):
            simulate_jacobian_hessian(gd_alpha=-0.1)

    def test_spatial_records(self) -> None:
        res = observations()
        newton = newton_spatial_record(res)
        self.assertEqual(newton["elements"][0]["name"], "Newton")
        self.assertEqual(len(newton["elements"][0]["points"]), res["newton_steps"] + 1)
        both = descent_spatial_record(res)
        self.assertEqual(
            [el["name"] for el in both["elements"]],
            ["Newton", "勾配降下"],
        )
        self.assertIn("模型始点", both["anchors"])


class JacobianHessianDocsTests(unittest.TestCase):
    def test_lesson_has_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 5)
        records = jacobian_hessian_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 5)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = jacobian_hessian_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = newton_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        self.assertEqual(len(frames[0]["frames"]["frames"]), 4)
        duel = newton_vs_descent_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        printed = printed_pair_frames()
        self.assertEqual(list(printed[0]), ["frames"])
        area = printed_area_compare()
        self.assertEqual(list(area[0]), ["compare"])
        blob = str(board) + str(frames) + str(duel) + str(printed) + str(area)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("模型の始点", source)
        self.assertIn("動画の測定ではない", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("Aoi", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.jacobian_hessian import rich_markdown, template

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
        from scripts.jacobian_hessian import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
