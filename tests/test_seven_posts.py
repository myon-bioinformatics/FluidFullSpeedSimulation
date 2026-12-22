"""Discrete acceptance for the seven new explainers."""
import unittest

from fluidlib.seven_post_sim import simulate_seven_posts


class SevenPostSimTests(unittest.TestCase):
    def test_discrete_acceptance(self) -> None:
        res = simulate_seven_posts()
        self.assertAlmostEqual(res["flux_11_wb"], 11.0 * res["flux_quantum_wb"], places=20)
        self.assertTrue(all(error < 1.0 for error in res["bend_errors_deg"]))
        self.assertEqual(round(res["critical_impact"], 1), 5.2)
        self.assertEqual(res["ring_teeth"], 24)
        self.assertEqual(res["cam_turn_deg"], 360.0)
        self.assertEqual(res["quintic"], (0.0, 0.5, 1.0))
        self.assertEqual(res["probability_expectation"], 2.2)
        self.assertAlmostEqual(res["vision_softmax_sum"], 1.0, places=12)
        self.assertAlmostEqual(res["vision_attention_sum"], 1.0, places=12)
        self.assertEqual(res["synapse_steps"], 5)
        self.assertFalse(res["animation_played"])


if __name__ == "__main__":
    unittest.main()
