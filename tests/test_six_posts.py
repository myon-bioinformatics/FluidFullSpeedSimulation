"""Discrete acceptance for the six explainer stills."""
import unittest

from fluidlib.six_post_sim import simulate_six_posts


class SixPostSimTests(unittest.TestCase):
    def test_discrete_acceptance(self) -> None:
        res = simulate_six_posts()
        self.assertAlmostEqual(res["rim_circulation"], res["stokes_exact"], places=6)
        self.assertEqual(res["stokes_printed"], 5.498)
        self.assertLess(abs(res["stokes_clip"] - res["stokes_exact"]), 0.01)
        self.assertEqual(res["gauss_printed"], 9.215)
        self.assertEqual(res["gauss_clip"], 9.215)
        self.assertEqual(res["stokes_field_divergence"], 0.0)
        self.assertAlmostEqual(res["laplace"], res["laplace_exact"], places=3)
        self.assertAlmostEqual(res["triangle_peak"], 1.0, places=2)
        self.assertEqual(res["guide_vanes_caption"], 12)
        self.assertEqual(res["runner_blades_caption"], 20)
        self.assertEqual(res["aeolipile_nozzles"], 2)
        self.assertEqual(res["eisach_pots"], 8)
        self.assertEqual(res["root_chambers"], 2)
        self.assertFalse(res["guide_vanes_drawn"])
        self.assertEqual(res["supination_flexion"], "contract")
        self.assertEqual(res["pronation_flexion"], "relax")
        self.assertFalse(res["animation_played"])


if __name__ == "__main__":
    unittest.main()
