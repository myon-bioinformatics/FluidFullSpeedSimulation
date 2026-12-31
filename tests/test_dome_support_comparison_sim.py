"""Unit tests for fluidlib.dome_support_comparison_sim (github.io #1118)."""

import math
import unittest

from fluidlib.dome_ring_stack_sim import simulate_dome_ring_stack
from fluidlib.dome_support_comparison_sim import (
    hoist_work_estimate,
    simulate_dome_support_comparison,
)


class DomeSupportComparisonTests(unittest.TestCase):
    def test_four_cases_and_chain_capacity_gate(self) -> None:
        base = simulate_dome_ring_stack(24, thickness_ratio=0.12)
        self.assertEqual(base["outcome"], "self_supporting")
        required = base["chain_tension_per_unit_length"]
        out = simulate_dome_support_comparison(
            24,
            thickness_ratio=0.12,
            chain_capacity_per_unit_length=required * 1.5,
        )
        self.assertEqual(len(out["cases"]), 4)
        by_case = {c["case"]: c for c in out["cases"]}
        # Stacking physics is identical; only the thrust gate differs.
        self.assertEqual(by_case["plain+no_chain"]["outcome"], "needs_buttress")
        self.assertEqual(by_case["herringbone+no_chain"]["outcome"], "needs_buttress")
        self.assertEqual(by_case["plain+chain"]["outcome"], "self_supporting")
        self.assertEqual(by_case["herringbone+chain"]["outcome"], "self_supporting")
        self.assertEqual(out["passing_count"], 2)
        self.assertAlmostEqual(
            by_case["plain+chain"]["chain_margin_per_unit_length"],
            required * 0.5,
            places=12,
        )
        self.assertAlmostEqual(
            by_case["plain+no_chain"]["chain_margin_per_unit_length"],
            -required,
            places=12,
        )

    def test_undersized_chain_still_needs_buttress(self) -> None:
        required = simulate_dome_ring_stack(24, thickness_ratio=0.12)[
            "chain_tension_per_unit_length"
        ]
        out = simulate_dome_support_comparison(
            24,
            thickness_ratio=0.12,
            chain_capacity_per_unit_length=required * 0.5,
        )
        self.assertEqual(out["passing_count"], 0)
        self.assertTrue(
            all(c["outcome"] == "needs_buttress" for c in out["cases"])
        )

    def test_herringbone_rescues_slippery_shell(self) -> None:
        required = simulate_dome_ring_stack(
            24, thickness_ratio=0.12, friction_coefficient=0.2
        )["chain_tension_per_unit_length"]
        out = simulate_dome_support_comparison(
            24,
            thickness_ratio=0.12,
            friction_coefficient=0.2,
            herringbone_bonus=2.0,
            chain_capacity_per_unit_length=required * 2.0,
        )
        by_case = {c["case"]: c for c in out["cases"]}
        self.assertEqual(by_case["plain+chain"]["outcome"], "needs_centering")
        self.assertLess(by_case["plain+chain"]["friction_margin"], 0.0)
        self.assertEqual(
            by_case["herringbone+chain"]["outcome"], "self_supporting"
        )
        self.assertGreaterEqual(
            by_case["herringbone+chain"]["friction_margin"], 0.0
        )
        self.assertEqual(out["passing_cases"], ["herringbone+chain"])

    def test_thin_shell_needs_centering_regardless_of_chain(self) -> None:
        out = simulate_dome_support_comparison(
            24,
            thickness_ratio=0.02,
            chain_capacity_per_unit_length=1e6,
        )
        self.assertEqual(out["passing_count"], 0)
        self.assertTrue(
            all(c["outcome"] == "needs_centering" for c in out["cases"])
        )
        self.assertTrue(
            all(c["worst_eccentricity_ratio"] > 1.0 for c in out["cases"])
        )

    def test_kern_ratio_is_three_times_eccentricity_ratio(self) -> None:
        out = simulate_dome_support_comparison(24, thickness_ratio=0.12)
        for case in out["cases"]:
            self.assertAlmostEqual(
                case["closed_kern_ratio"],
                3.0 * case["closed_eccentricity_ratio"],
                places=12,
            )
            self.assertEqual(
                case["within_kern_closed"], case["closed_kern_ratio"] <= 1.0
            )

    def test_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_dome_support_comparison(
                24, chain_capacity_per_unit_length=-1.0
            )
        with self.assertRaises(ValueError):
            simulate_dome_support_comparison(24, herringbone_bonus=-0.5)
        with self.assertRaises(ValueError):
            simulate_dome_support_comparison(0)

    def test_hoist_work_estimate(self) -> None:
        out = hoist_work_estimate(
            1000.0, lift_height_m=10.0, drum_radius_m=0.25,
            gear_ratio=10.0, efficiency=0.8,
        )
        weight = 1000.0 * 9.80665
        self.assertAlmostEqual(out["weight_n"], weight, places=9)
        self.assertAlmostEqual(out["useful_work_j"], weight * 10.0, places=6)
        self.assertAlmostEqual(
            out["input_work_j"], weight * 10.0 / 0.8, places=6
        )
        self.assertAlmostEqual(out["drum_torque_nm"], weight * 0.25, places=9)
        self.assertAlmostEqual(
            out["input_torque_nm"], weight * 0.25 / 8.0, places=9
        )
        self.assertAlmostEqual(
            out["input_turns"], 10.0 * out["drum_turns"], places=12
        )
        self.assertAlmostEqual(
            out["drum_turns"], 10.0 / (2.0 * math.pi * 0.25), places=12
        )

    def test_hoist_invalid_inputs(self) -> None:
        for kwargs in (
            {"mass_kg": 0.0},
            {"efficiency": 0.0},
            {"efficiency": 1.5},
            {"drum_radius_m": -1.0},
            {"gear_ratio": 0.0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    hoist_work_estimate(**kwargs)


if __name__ == "__main__":
    unittest.main()
