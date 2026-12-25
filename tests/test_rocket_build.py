"""Acceptance checks for the rocket-building walk."""

import unittest
from pathlib import Path

from fluidlib.rocket_build_sim import BUILD_ORDER, simulate_rocket_build
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference


class RocketBuildSimTests(unittest.TestCase):
    def test_rocket_build_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_ssis_reference("rocket_build")
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_rocket_build_reference.py",
        )
        facts = ref.rocket_build_display_facts()
        self.assertFalse(facts["video_prints_orbit_radius"])
        self.assertFalse(facts["video_prints_earth_mass"])

    def test_walk_uses_steps_and_the_printed_speeds(self) -> None:
        result = simulate_rocket_build()
        self.assertEqual(result["states"], list(BUILD_ORDER))
        self.assertEqual(result["axis"], "step")
        self.assertFalse(result["timeline_printed"])
        self.assertEqual([frame["step"] for frame in result["frames"]], list(range(len(BUILD_ORDER))))
        self.assertEqual(result["final_progress"], 1.0)
        self.assertTrue(all(frame["rate"] is None for frame in result["frames"]))
        self.assertEqual(result["propellant_share"], 0.9)
        self.assertAlmostEqual(result["remaining_share"], 0.1, places=12)
        self.assertAlmostEqual(result["printed_exhaust_mps"], 10000.0 / 3.6, places=12)
        self.assertAlmostEqual(result["printed_orbit_mps"], 28000.0 / 3.6, places=12)
        self.assertTrue(result["printed_orbit_exceeds_exhaust"])
        self.assertEqual(result["printed_oxygen_c"], -183.0)
        self.assertEqual(result["stages"], 2)
        self.assertEqual(result["stages_after_separation"], 1)
        self.assertGreater(result["model_circular_orbit_mps"], 0.0)
        self.assertFalse(result["printed_orbit_equals_model_circular"])
        self.assertGreater(result["model_escape_mps"], result["model_circular_orbit_mps"])
        self.assertIn("burnout_velocity_mps", result["burnout"])
        self.assertEqual(result["last_state"], "orbit")
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_rocket_build(), result)


if __name__ == "__main__":
    unittest.main()
