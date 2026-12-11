"""Unit tests for fluidlib.watt_balance_sim."""

import unittest

from fluidlib.watt_balance_sim import simulate_watt_balance_sweep


class WattBalanceSimTests(unittest.TestCase):
    def test_integrated_electrical_and_mechanical_work_agree_across_bl(self) -> None:
        res1 = simulate_watt_balance_sweep(1.25, bl_factor=8.0, steps=200, sample_count=8)
        res2 = simulate_watt_balance_sweep(1.25, bl_factor=32.0, steps=200)
        self.assertLess(res1["rel_work_err"], 1e-12)
        self.assertAlmostEqual(res1["inferred_mass_kg"], 1.25, places=12)
        self.assertAlmostEqual(res2["inferred_mass_kg"], 1.25, places=12)
        self.assertAlmostEqual(res1["displacement_m"], 0.004, places=9)
        self.assertGreaterEqual(len(res1["samples"]), 8)
        mid = res1["samples"][len(res1["samples"]) // 2 - 1]
        self.assertAlmostEqual(mid["electrical_work_j"], mid["mechanical_work_j"], places=12)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_watt_balance_sweep(0.0, 10.0)
        with self.assertRaises(ValueError):
            simulate_watt_balance_sweep(1.0, -5.0)
        with self.assertRaises(ValueError):
            simulate_watt_balance_sweep(1.0, 10.0, steps=True)  # type: ignore[arg-type]
        with self.assertRaises(ValueError):
            simulate_watt_balance_sweep(1.0, 10.0, sample_count=-1)


if __name__ == "__main__":
    unittest.main()
