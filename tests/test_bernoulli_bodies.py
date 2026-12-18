"""Acceptance for Bernoulli body stills and bypass conservation."""

from __future__ import annotations

import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.bernoulli_bodies_guide import (
    bernoulli_stages_board,
    body_compare_records,
    numeric_frames,
)
from fluidlib.bernoulli_bodies_sim import (
    BODIES,
    body_polyline,
    simulate_bernoulli_bodies,
    simulate_bypass_channel,
)


class BernoulliBodiesTests(unittest.TestCase):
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
        res = simulate_bernoulli_bodies()
        self.assertAlmostEqual(res["stagnation_cp"], 1.0, places=12)
        self.assertAlmostEqual(res["equator_cp"], -3.0, places=12)
        self.assertAlmostEqual(res["drag_coefficient"], 0.0, places=9)
        self.assertAlmostEqual(res["lift_coefficient"], 0.0, places=9)
        self.assertAlmostEqual(res["head_residual_pa"], 0.0, places=9)
        self.assertTrue(res["all_channels_conserved"])

    def test_bypass_conservation_per_body(self):
        for kind in BODIES:
            with self.subTest(kind=kind):
                ch = simulate_bypass_channel(kind, steps=30, initial_packets=90, branch_rate=4)
                self.assertTrue(ch["conserved"])
                self.assertEqual(ch["history"][0]["total"], 90)
                self.assertEqual(ch["history"][-1]["total"], 90)

    def test_polylines_close(self):
        for kind in BODIES:
            with self.subTest(kind=kind):
                poly = body_polyline(kind, samples=32)
                self.assertEqual(poly[0], poly[-1])
                self.assertGreaterEqual(len(poly), 9)

    def test_still_records(self):
        res = simulate_bernoulli_bodies(sample_count=4)
        self.assertEqual(len(bernoulli_stages_board()), 1)
        self.assertEqual(len(body_compare_records(res)), 1)
        self.assertEqual(len(numeric_frames(res)), 1)

    def test_invalid_body(self):
        with self.assertRaises(ValueError):
            simulate_bypass_channel("sphere")
        with self.assertRaises(ValueError):
            body_polyline("sphere")


if __name__ == "__main__":
    unittest.main()
