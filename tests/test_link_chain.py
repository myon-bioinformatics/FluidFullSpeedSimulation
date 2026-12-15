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
                self.assertAlmostEqual(d, 0.8, places=12)
            angles = [
                math.atan2(y2 - y1, x2 - x1)
                for (x1, y1), (x2, y2) in zip(nodes, nodes[1:])
            ]
            for a, b in zip(angles, angles[1:]):
                turn = math.degrees(abs(math.remainder(b - a, math.tau)))
                self.assertLessEqual(turn, 35.0 + 1e-9)

    def test_preserves_sub_decimal_geometry_in_returned_frames(self) -> None:
        length = 1e-5
        path = [(0.0, 0.0), (length, 0.0)]
        result = simulate_link_chain(path, n_links=3, link_length=length)
        self.assertEqual([f["step"] for f in result["frames"]], [0, 1])
        errors = []
        for frame, head in zip(result["frames"], path, strict=True):
            nodes = frame["nodes"]
            self.assertEqual(nodes[0], list(head))
            for a, b in zip(nodes, nodes[1:]):
                self.assertTrue(math.isclose(math.dist(a, b), length, rel_tol=1e-12))
                errors.append(abs(math.dist(a, b) - length))
        self.assertAlmostEqual(result["max_length_error"], max(errors), places=18)

    def test_wave_path_preserves_small_displacements(self) -> None:
        path = snake_wave_path(steps=5, dx=1e-5, amplitude=1e-6, cycles=1.0)
        self.assertAlmostEqual(path[1][0], 1e-5, places=18)
        self.assertAlmostEqual(path[1][1], 1e-6, places=18)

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
