"""Acceptance and still-projection checks for Klein-Gordon packets."""

from __future__ import annotations

import math
import json
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.klein_gordon_packet_guide import (
    KG_STEPS,
    history_frames,
    kg_lesson_records,
    kg_stages_board,
    mass_compare,
    numeric_frames,
    residual_bento,
)
from fluidlib.klein_gordon_packet_sim import (
    closed_form_velocities,
    compare_massless_vs_massive,
    packet_spatial_record,
    simulate_klein_gordon_packet,
)
from scripts.klein_gordon_packet import DOC, observations, report


class KleinGordonPacketSimTests(unittest.TestCase):
    def test_ssis_vendor_and_tweet_example(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_klein_gordon",
            root / "vendor/ssis_klein_gordon_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_klein_gordon_reference.py",
        )
        tweet = ref.tweet_example_velocities()
        self.assertAlmostEqual(tweet["group_over_c"], 1.0 / math.sqrt(2.0), places=12)
        self.assertAlmostEqual(tweet["phase_over_c"], math.sqrt(2.0), places=12)
        self.assertAlmostEqual(tweet["phase_group_product"], tweet["c_squared"], places=12)

    def test_massless_nondispersive_residual(self) -> None:
        res = simulate_klein_gordon_packet(mass=0.0, k0=1.0, sample_count=4)
        self.assertFalse(res["dispersive"])
        self.assertAlmostEqual(res["phase_velocity"], res["c"], places=12)
        self.assertAlmostEqual(res["group_velocity"], res["c"], places=12)
        self.assertLess(res["product_error"], 1e-12)
        self.assertLess(res["group_speed_error"], 1e-3)
        self.assertLess(abs(res["width_growth"]), 1e-3)

    def test_massive_phase_group_product_and_spread(self) -> None:
        pair = compare_massless_vs_massive(sample_count=5)
        massive = pair["massive"]
        massless = pair["massless"]
        self.assertTrue(massive["dispersive"])
        self.assertLess(massive["product_error"], 1e-12)
        self.assertAlmostEqual(
            massive["phase_velocity"] * massive["group_velocity"],
            massive["c_squared"],
            places=12,
        )
        self.assertLess(massive["group_speed_error"], 0.05)
        # Massive packet spreads; massless stays nearly fixed.
        self.assertGreater(massive["width_growth"], massless["width_growth"])
        self.assertGreater(massive["width_growth"], 1e-3)
        self.assertAlmostEqual(
            pair["tweet"]["group_over_c"], 1.0 / math.sqrt(2.0), places=12)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_klein_gordon_packet(mass=-1.0)
        with self.assertRaises(ValueError):
            simulate_klein_gordon_packet(n_x=8)
        with self.assertRaises(ValueError):
            simulate_klein_gordon_packet(k0=0.0, mass=1.0)
        with self.assertRaises(ValueError):
            closed_form_velocities(0.0, mass=1.0)
        with self.assertRaises(ValueError):
            simulate_klein_gordon_packet(t_end=-1.0)

    def test_spatial_record_has_intensity_polyline(self) -> None:
        spatial = packet_spatial_record(observations()["massive"])
        names = [el["name"] for el in spatial["elements"]]
        self.assertEqual(names, ["|ψ|²", "Re ψ"])
        self.assertGreaterEqual(len(spatial["elements"][0]["points"]), 16)


class KleinGordonPacketDocsTests(unittest.TestCase):
    def test_lesson_has_five_still_steps(self) -> None:
        self.assertEqual(len(KG_STEPS), 5)
        records = kg_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 5)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = kg_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = mass_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = residual_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        hist = history_frames(res["massive"])
        self.assertEqual(list(hist[0]), ["frames"])
        blob = str(board) + str(frames) + str(duel) + str(bento) + str(hist)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("Klein-Gordon", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("<!-- errors -->", source)

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.klein_gordon_packet import DOC, observations, report, rich_markdown, template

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
        from scripts.klein_gordon_packet import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("bento", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
