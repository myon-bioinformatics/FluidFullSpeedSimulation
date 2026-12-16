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

    def test_hold_preserves_the_pose_then_retraces_the_head_only(self):
        path = snake_wave_path(steps=20)[:15]
        path += [path[-1]] * 2 + path[-2::-1]
        frames = simulate_link_chain(path, link_length=0.8, max_bend_deg=35)["frames"]
        self.assertEqual([f["step"] for f in frames], list(range(len(path))))
        self.assertEqual([f["nodes"][0] for f in frames], list(map(list, path)))
        for index in (15, 16):
            self.assertEqual(frames[index]["nodes"], frames[14]["nodes"])
            self.assertIsNot(frames[index]["nodes"][1], frames[14]["nodes"][1])

    def test_small_nonzero_vector_keeps_its_direction(self):
        for scale in (1.0, 1e-14):
            nodes = simulate_link_chain([(0, 0), (-scale, scale)], n_links=2,
                                        link_length=scale)["frames"][-1]["nodes"]
            self.assertAlmostEqual(nodes[1][0] / scale, -1.0)
            self.assertAlmostEqual(nodes[1][1] / scale, 0.0)

    def test_foot_root_plants_the_tail_and_preserves_lengths(self) -> None:
        # Drive the planted foot along the ground; free end follows upward.
        path = [(0.0, 0.0), (0.4, 0.0), (0.8, 0.0)]
        result = simulate_link_chain(path, n_links=4, link_length=1.0, max_bend_deg=50.0, root="foot")
        self.assertEqual(result["root"], "foot")
        self.assertLess(result["max_length_error"], 1e-9)
        for frame, foot in zip(result["frames"], path, strict=True):
            nodes = frame["nodes"]
            self.assertEqual(nodes[-1], list(foot))
            for a, b in zip(nodes, nodes[1:]):
                self.assertAlmostEqual(math.dist(a, b), 1.0, places=12)

    def test_tail_root_hold_keeps_the_pose(self) -> None:
        path = [(0.0, 0.0), (0.3, 0.0), (0.3, 0.0)]
        frames = simulate_link_chain(path, n_links=3, link_length=0.5, root="tail")["frames"]
        self.assertEqual(frames[1]["nodes"], frames[2]["nodes"])
        self.assertIsNot(frames[2]["nodes"][0], frames[1]["nodes"][0])

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0)], n_links=4)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], n_links=1)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], link_length=0.0)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], max_bend_deg=0.0)
        with self.assertRaises(ValueError):
            simulate_link_chain([(0, 0), (1, 0)], root="hip")


if __name__ == "__main__":
    unittest.main()
