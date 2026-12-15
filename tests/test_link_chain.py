"""Tests for the 2D articulated link-chain solver in fluidlib.link_chain."""

import math
import unittest

from fluidlib.link_chain import simulate_link_chain, snake_wave_path


class LinkChainTests(unittest.TestCase):
    def test_preserves_link_length_and_respects_max_bend_angle(self) -> None:
        path = snake_wave_path(steps=16, dx=0.45, amplitude=1.4, cycles=1.5)
        res = simulate_link_chain(path, n_links=6, link_length=0.8, max_bend_deg=35.0)
        self.assertEqual(len(res["frames"]), 16)
        self.assertLess(res["max_length_error"], 1e-9)
        self.assertLessEqual(res["max_observed_bend_deg"], 35.0 + 1e-6)
        for frame in res["frames"]:
            nodes = frame["nodes"]
            self.assertEqual(len(nodes), 6)
            for k in range(1, len(nodes)):
                d = math.hypot(nodes[k][0] - nodes[k - 1][0], nodes[k][1] - nodes[k - 1][1])
                self.assertAlmostEqual(d, 0.8, places=3)

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0)], n_links=4)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], n_links=1)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], link_length=0.0)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], max_bend_deg=0.0)


if __name__ == "__main__":
    unittest.main()
