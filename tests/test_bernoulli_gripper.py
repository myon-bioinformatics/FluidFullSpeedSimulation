"""Acceptance for Bernoulli gripper stills and radial-channel conservation."""

from __future__ import annotations

import math
import json
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.bernoulli_gripper_guide import (
    gripper_stages_board,
    lift_compare_records,
    numeric_frames,
)
from fluidlib.bernoulli_gripper_sim import (
    pad_polyline,
    simulate_bernoulli_gripper,
    simulate_radial_channel,
)


class BernoulliGripperTests(unittest.TestCase):
    def test_ssis_vendor_path_and_landmarks(self):
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_bernoulli_potential_flow",
            root / "vendor/ssis_bernoulli_potential_flow_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_bernoulli_potential_flow_reference.py",
        )
        res = simulate_bernoulli_gripper()
        q = res["flow_m3_s"]
        r0 = res["inner_radius_m"]
        r1 = res["outer_radius_m"]
        h = res["gap_m"]
        rho = res["density_kg_m3"]
        self.assertAlmostEqual(
            res["inner_speed_mps"], q / (2.0 * math.pi * r0 * h), places=12
        )
        self.assertAlmostEqual(
            res["lift_n"],
            (rho * q * q / (4.0 * math.pi * h * h)) * math.log(r1 / r0),
            places=12,
        )
        self.assertAlmostEqual(res["head_residual_pa"], 0.0, places=9)
        self.assertTrue(res["channel_conserved"])

    def test_radial_channel_conservation(self):
        ch = simulate_radial_channel(steps=30, initial_packets=90, branch_rate=4)
        self.assertTrue(ch["conserved"])
        self.assertEqual(ch["history"][0]["total"], 90)
        self.assertEqual(ch["history"][-1]["total"], 90)

    def test_pad_polyline_closes(self):
        poly = pad_polyline(samples=32)
        self.assertEqual(poly[0], poly[32])  # outer loop closes before inner
        self.assertGreaterEqual(len(poly), 9)

    def test_still_records(self):
        res = simulate_bernoulli_gripper(sample_count=4)
        self.assertEqual(len(gripper_stages_board()), 1)
        self.assertEqual(len(lift_compare_records(res)), 1)
        self.assertEqual(len(numeric_frames(res)), 1)

    def test_invalid_radii(self):
        with self.assertRaises(ValueError):
            simulate_bernoulli_gripper(outer_radius_m=0.01, inner_radius_m=0.02)
        with self.assertRaises(ValueError):
            pad_polyline(outer_radius_m=0.01, inner_radius_m=0.05)


    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.bernoulli_gripper import DOC, observations, report, rich_markdown, template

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

    def test_rich_export(self):
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.bernoulli_gripper import DOC, observations, rich_markdown

        self.assertEqual(rich_markdown(observations(), toon=toon),
                         DOC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
