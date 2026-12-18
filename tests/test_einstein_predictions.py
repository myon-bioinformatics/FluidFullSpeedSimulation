"""Acceptance for Einstein prediction stills and SSIS ratio checks."""

from __future__ import annotations

import math
import unittest
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.einstein_predictions_guide import (
    catalog_frames,
    confirmed_compare,
    einstein_stages_board,
    numeric_frames,
)
from fluidlib.einstein_predictions_sim import simulate_einstein_predictions


class EinsteinPredictionsTests(unittest.TestCase):
    def test_ssis_vendor_and_identities(self):
        root = Path(__file__).resolve().parents[1]
        ref = load_cli_args().load_vendored(
            "ffss_ssis_einstein_gr",
            root / "vendor/ssis_einstein_gr_reference.py",
        )
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_einstein_gr_reference.py",
        )
        res = simulate_einstein_predictions()
        self.assertAlmostEqual(res["shadow_over_horizon"], math.sqrt(27.0) / 2.0, places=12)
        self.assertLess(res["shadow_ratio_error"], 1e-12)
        self.assertLess(res["max_lorentz_factor_error"], 1e-12)
        self.assertEqual(res["confirmed_count"], 4)
        self.assertEqual(res["unconfirmed_count"], 2)

    def test_still_records(self):
        res = simulate_einstein_predictions(sample_count=2)
        self.assertEqual(len(einstein_stages_board()), 1)
        self.assertEqual(len(confirmed_compare(res)), 1)
        self.assertEqual(len(numeric_frames(res)), 1)
        self.assertEqual(len(catalog_frames(res)), 1)

    def test_rejects_bad_beta(self):
        with self.assertRaises(ValueError):
            simulate_einstein_predictions(beta_samples=(1.0,))
        with self.assertRaises(ValueError):
            simulate_einstein_predictions(beta_samples=())


if __name__ == "__main__":
    unittest.main()
