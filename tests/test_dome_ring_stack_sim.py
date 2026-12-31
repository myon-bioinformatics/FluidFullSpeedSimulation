"""Unit tests for fluidlib.dome_ring_stack_sim (github.io #1118, FFS layer)."""

import unittest

from fluidlib.dome_ring_stack_sim import simulate_dome_ring_stack


class DomeRingStackSimTests(unittest.TestCase):
    def test_thick_shell_stacks_without_centering_thin_needs_it(self) -> None:
        thick = simulate_dome_ring_stack(24, thickness_ratio=0.12)
        self.assertEqual(thick["outcome"], "self_supporting")
        self.assertIsNone(thick["first_failing_stage"])
        thin = simulate_dome_ring_stack(24, thickness_ratio=0.02)
        self.assertEqual(thin["outcome"], "needs_centering")
        self.assertIsNotNone(thin["first_failing_stage"])
        self.assertGreater(thin["worst_eccentricity_ratio"], 1.0)
        # Eccentricity ratio scales inversely with thickness.
        self.assertAlmostEqual(
            thin["worst_eccentricity_ratio"] / thick["worst_eccentricity_ratio"],
            0.12 / 0.02,
            places=6,
        )

    def test_open_ring_stage_is_worst_not_closed_shell(self) -> None:
        out = simulate_dome_ring_stack(24, thickness_ratio=0.08)
        self.assertEqual(out["outcome"], "self_supporting")
        self.assertGreater(
            out["worst_eccentricity_ratio"], out["closed_eccentricity_ratio"]
        )
        self.assertEqual(len(out["stages"]), 24)
        self.assertTrue(all(s["self_supporting"] for s in out["stages"]))

    def test_ring_refinement_converges(self) -> None:
        coarse = simulate_dome_ring_stack(24, thickness_ratio=0.08)
        fine = simulate_dome_ring_stack(192, thickness_ratio=0.08)
        self.assertAlmostEqual(
            coarse["closed_eccentricity_ratio"],
            fine["closed_eccentricity_ratio"],
            delta=0.02,
        )
        self.assertAlmostEqual(
            coarse["springing_thrust_normalised"],
            fine["springing_thrust_normalised"],
            delta=0.02,
        )

    def test_friction_and_herringbone_bonus(self) -> None:
        slippery = simulate_dome_ring_stack(
            24, thickness_ratio=0.12, friction_coefficient=0.2
        )
        self.assertEqual(slippery["outcome"], "needs_centering")
        self.assertGreater(slippery["max_required_friction"], 0.2)
        bonded = simulate_dome_ring_stack(
            24,
            thickness_ratio=0.12,
            friction_coefficient=0.2,
            herringbone_bonus=2.0,
        )
        self.assertEqual(bonded["outcome"], "self_supporting")
        self.assertAlmostEqual(bonded["available_friction"], 0.6, places=12)

    def test_chain_tension_positive_and_samples(self) -> None:
        out = simulate_dome_ring_stack(24, sample_count=5)
        self.assertGreater(out["springing_thrust_normalised"], 0.0)
        self.assertGreater(out["chain_tension_per_unit_length"], 0.0)
        self.assertEqual(len(out["stages"]), 5)

    def test_invalid_inputs(self) -> None:
        for kwargs in (
            {"thickness_ratio": 0.0},
            {"thickness_ratio": 1.0},
            {"radius_m": -1.0},
            {"springing_angle_deg": 120.0},
            {"friction_coefficient": -0.1},
            {"herringbone_bonus": -1.0},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_dome_ring_stack(24, **kwargs)
        with self.assertRaises(ValueError):
            simulate_dome_ring_stack(0)


if __name__ == "__main__":
    unittest.main()
