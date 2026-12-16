"""Tests for foot-rooted bipedal gait axis variations."""

import math
import unittest

from fluidlib.foot_gait import (
    GAIT_AXIS_PRESETS,
    gait_axis_preset,
    list_gait_styles,
    simulate_foot_gait_cycle,
    simulate_foot_gait_pose,
    simulate_gait_style_gallery,
)


class FootGaitTests(unittest.TestCase):
    def test_lists_sixteen_named_styles(self) -> None:
        styles = list_gait_styles()
        self.assertEqual(len(styles), 16)
        self.assertEqual(styles[0], "walk")
        self.assertEqual(styles[-1], "sprint")
        self.assertEqual(set(styles), set(GAIT_AXIS_PRESETS))

    def test_pose_plants_stance_foot_and_preserves_segment_lengths(self) -> None:
        thigh = shank = 0.8
        trunk = 0.5
        for style in list_gait_styles():
            with self.subTest(style=style):
                pose = simulate_foot_gait_pose(
                    style, thigh_length=thigh, shank_length=shank, trunk_length=trunk, phase=0.5
                )
                nodes = pose["nodes"]
                self.assertEqual(pose["stance_foot"], nodes["stance_foot"])
                self.assertAlmostEqual(nodes["stance_foot"][0], 0.0, places=12)
                self.assertLess(pose["max_length_error"], 1e-9)
                self.assertAlmostEqual(
                    math.dist(nodes["stance_foot"], nodes["stance_knee"]), shank, places=12
                )
                self.assertAlmostEqual(
                    math.dist(nodes["stance_knee"], nodes["hip"]), thigh, places=12
                )
                self.assertAlmostEqual(
                    math.dist(nodes["hip"], nodes["swing_knee"]), thigh, places=12
                )
                self.assertAlmostEqual(
                    math.dist(nodes["swing_knee"], nodes["swing_foot"]), shank, places=12
                )
                self.assertAlmostEqual(
                    math.dist(nodes["hip"], nodes["trunk_tip"]), trunk, places=12
                )

    def assert_skeleton(self, frame, planted, thigh, shank, trunk):
        nodes = frame["nodes"]
        hip = nodes["hip"]
        self.assertEqual(nodes["stance_foot"], planted)
        self.assertAlmostEqual(frame["axes"]["hip_height"], hip[1] - planted[1])
        self.assertAlmostEqual(math.dist(hip, nodes["trunk_tip"]), trunk, places=12)
        for leg in ("stance", "swing"):
            foot, knee = nodes[leg + "_foot"], nodes[leg + "_knee"]
            reach = math.dist(foot, hip)
            self.assertGreaterEqual(reach, abs(thigh - shank) - 1e-12)
            self.assertLessEqual(reach, thigh + shank + 1e-12)
            self.assertAlmostEqual(math.dist(foot, knee), shank, places=12)
            self.assertAlmostEqual(math.dist(knee, hip), thigh, places=12)

    def test_long_stride_preserves_both_targets_and_uses_one_hip(self):
        pose = simulate_foot_gait_pose(axes={"hip_height": 1, "stride": 1.5}, phase=0.5)
        self.assert_skeleton(pose, [0.0, 0.0], 1, 1, 0.6)
        nodes = pose["nodes"]
        self.assertEqual(nodes["swing_foot"], [3.0, 0.12])
        for leg in ("stance", "swing"):
            self.assertAlmostEqual(math.dist(nodes[leg + "_foot"], nodes["hip"]), 2)
        self.assertGreater(nodes["hip"][1], 0)
        self.assertLess(pose["max_length_error"], 1e-12)

    def test_inner_reach_and_coincident_targets(self):
        for thigh, shank in ((1.5, 0.5), (0.5, 1.5), (1, 1)):
            pose = simulate_foot_gait_pose(
                axes={"hip_height": 0.25, "stride": 0, "swing_clearance": 0.25},
                thigh_length=thigh, shank_length=shank,
            )
            self.assert_skeleton(pose, [0, 0], thigh, shank, 0.6)
            self.assertEqual(pose["nodes"]["swing_foot"], [0, 0.5])
            if thigh == shank:
                self.assertEqual(pose["nodes"]["hip"], [0, 0.5])

    def test_all_styles_at_every_cycle_sample(self):
        for style, recipe in GAIT_AXIS_PRESETS.items():
            for thigh, shank in ((1, 1), (1.6, 0.4)):
                with self.subTest(style=style, thigh=thigh):
                    cycle = simulate_foot_gait_cycle(
                        style, thigh_length=thigh, shank_length=shank, steps=240
                    )
                    planted = [0.0, recipe["toe_rise"] * shank]
                    self.assertEqual(len(cycle["frames"]), 240)
                    for i, frame in enumerate(cycle["frames"]):
                        self.assertEqual(frame["phase"], i / 239)
                        self.assert_skeleton(frame, planted, thigh, shank, 0.6)
                    self.assertLess(cycle["max_length_error"], 1e-12)

    def test_tiptoe_raises_contact_and_sprint_leans_forward(self) -> None:
        tip = simulate_foot_gait_pose("tiptoe", phase=0.5)
        walk = simulate_foot_gait_pose("walk", phase=0.5)
        sprint = simulate_foot_gait_pose("sprint", phase=0.5)
        self.assertGreater(tip["stance_foot"][1], walk["stance_foot"][1])
        self.assertGreater(sprint["axes"]["trunk_lean_deg"], walk["axes"]["trunk_lean_deg"])
        self.assertGreater(abs(sprint["axes"]["stride"]), abs(walk["axes"]["stride"]))

    def test_cycle_keeps_foot_planted_across_phases(self) -> None:
        cycle = simulate_foot_gait_cycle("run", steps=12)
        planted = cycle["stance_foot"]
        self.assertEqual(len(cycle["frames"]), 12)
        self.assertLess(cycle["max_length_error"], 1e-9)
        for frame in cycle["frames"]:
            self.assertEqual(frame["nodes"]["stance_foot"], planted)
            self.assertEqual(frame["nodes"]["stance_foot"], cycle["stance_foot"])

    def test_gallery_covers_all_styles_on_shared_base(self) -> None:
        gallery = simulate_gait_style_gallery()
        self.assertEqual(gallery["styles"], list_gait_styles())
        self.assertEqual(len(gallery["poses"]), 16)
        self.assertLess(gallery["max_length_error"], 1e-9)
        for pose in gallery["poses"]:
            self.assertEqual(pose["stance_foot"][0], gallery["stance_foot"][0])

    def test_custom_axes_and_preset_copy(self) -> None:
        preset = gait_axis_preset("slink")
        preset["trunk_lean_deg"] = 0.0
        self.assertEqual(GAIT_AXIS_PRESETS["slink"]["trunk_lean_deg"], 36.0)
        custom = simulate_foot_gait_pose(
            axes={"trunk_lean_deg": 20.0, "hip_height": 0.7, "stride": 0.5}, phase=0.4
        )
        self.assertEqual(custom["style"], "custom")
        self.assertEqual(custom["axes"]["trunk_lean_deg"], 20.0)
        default = simulate_foot_gait_pose()
        self.assertEqual(default["style"], "walk")

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_foot_gait_pose("moonwalk")
        with self.assertRaises(ValueError):
            simulate_foot_gait_pose("walk", thigh_length=0.0)
        with self.assertRaises(ValueError):
            simulate_foot_gait_pose("walk", phase=1.5)
        with self.assertRaises(ValueError):
            simulate_foot_gait_cycle("walk", steps=1)
        with self.assertRaises(ValueError):
            simulate_foot_gait_pose("walk", axes={"trunk_lean_deg": 5.0})
        with self.assertRaises(ValueError):
            simulate_foot_gait_pose(axes={"unknown": 1.0})
        with self.assertRaises(ValueError):
            simulate_gait_style_gallery(styles=())


if __name__ == "__main__":
    unittest.main()
