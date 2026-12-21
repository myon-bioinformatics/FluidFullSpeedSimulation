"""Acceptance and still-projection checks for Gamma quadrature stills."""

import math
import json
import unittest
from unittest.mock import patch

from fluidlib.gamma_quadrature_guide import (
    LESSON_STEPS,
    gamma_lesson_records,
    gamma_stages_board,
    gamma_table_frames,
    quad_vs_gamma_compare,
    residual_bento,
)
from fluidlib.gamma_quadrature_sim import (
    gamma_spatial_record,
    quadrature_gamma,
    simulate_gamma_quadrature,
)
from scripts.gamma_quadrature import DOC, observations, report


class GammaQuadratureSimTests(unittest.TestCase):
    def test_quadrature_matches_math_gamma(self) -> None:
        res = simulate_gamma_quadrature()
        self.assertEqual(res["z_values"], (0.5, 1.5, 2.5, 3.7))
        self.assertTrue(res["quad_accepted"])
        self.assertLess(res["max_quad_error"], res["quad_tolerance"])
        for row in res["rows"]:
            self.assertAlmostEqual(row["quadrature"], math.gamma(row["z"]), places=10)
        self.assertAlmostEqual(quadrature_gamma(1.0), 1.0, places=10)

    def test_half_and_factorial_identities(self) -> None:
        res = simulate_gamma_quadrature()
        self.assertTrue(res["half_accepted"])
        self.assertAlmostEqual(res["half_quadrature"], math.sqrt(math.pi), places=10)
        self.assertAlmostEqual(math.gamma(0.5), math.sqrt(math.pi), places=12)
        self.assertTrue(res["factorial_accepted"])
        self.assertEqual(res["max_factorial_error"], 0.0)
        for row in res["factorial_rows"]:
            self.assertEqual(row["gamma_n_plus_1"], row["factorial_n"])
            self.assertAlmostEqual(row["quadrature"], row["factorial_n"], places=10)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            quadrature_gamma(0.0)
        with self.assertRaises(ValueError):
            quadrature_gamma(0.25)
        with self.assertRaises(ValueError):
            simulate_gamma_quadrature(z_values=())
        with self.assertRaises(ValueError):
            simulate_gamma_quadrature(factorial_n=(0,))

    def test_repeated_quadrature_reuses_only_this_report(self) -> None:
        args = {"z_values": (0.5, 2.0, 0.5, 2.0), "factorial_n": (1, 1, 2)}
        with patch("fluidlib.gamma_quadrature_sim.quadrature_gamma",
                   wraps=quadrature_gamma) as measured:
            first = simulate_gamma_quadrature(**args)
            self.assertEqual([call.args[0] for call in measured.call_args_list],
                             [0.5, 2.0, 3.0])
            measured.reset_mock()
            second = simulate_gamma_quadrature(**args, u_max=4.0, panels=51)
            self.assertEqual([call.args[0] for call in measured.call_args_list],
                             [0.5, 2.0, 3.0])
        self.assertEqual(first["z_values"], args["z_values"])
        self.assertEqual(len(first["rows"]), 4)
        self.assertEqual([row["n"] for row in first["factorial_rows"]], [1, 1, 2])
        self.assertEqual(first["rows"][0], first["rows"][2])
        self.assertEqual(first["rows"][1], first["rows"][3])
        self.assertEqual(first["half_quadrature"], first["rows"][0]["quadrature"])
        self.assertEqual(first["factorial_rows"][0]["quadrature"],
                         first["rows"][1]["quadrature"])
        self.assertEqual(first["factorial_rows"][0], first["factorial_rows"][1])
        for row in second["rows"]:
            self.assertEqual(row["quadrature"],
                             quadrature_gamma(row["z"], u_max=4.0, panels=51))
        self.assertEqual(second["panels"], 52)
        self.assertNotEqual(first["half_quadrature"], second["half_quadrature"])

    def test_repeated_quadrature_does_not_hide_invalid_inputs(self) -> None:
        for args in (
            {"z_values": (0.5, 0.5, True)},
            {"z_values": (0.5, 0.5, float("nan"))},
            {"z_values": (0.5, 0.5), "factorial_n": (1, True)},
            {"z_values": (0.5, 0.5), "panels": 1},
        ):
            with self.subTest(args=args), self.assertRaises(ValueError):
                simulate_gamma_quadrature(**args)

    def test_spatial_record_is_not_3d(self) -> None:
        record = gamma_spatial_record(observations())
        self.assertEqual(record["elements"][0]["name"], "quadrature")
        self.assertEqual(len(record["elements"][0]["points"]), 4)
        self.assertNotIn("surface", str(record).lower())


class GammaQuadratureDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = gamma_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = gamma_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = gamma_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 4)
        frames = gamma_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = quad_vs_gamma_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = residual_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("ガンマ", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("Aoi", source)
        self.assertIn("静止表", source)
        self.assertNotIn("SSIS Gamma", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.gamma_quadrature import rich_markdown, template

        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(res), res).split("## 再現手順", 1)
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
        from scripts.gamma_quadrature import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)
        self.assertIn("bento", text)


if __name__ == "__main__":
    unittest.main()
