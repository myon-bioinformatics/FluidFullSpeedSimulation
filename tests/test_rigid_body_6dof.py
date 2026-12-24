"""Acceptance and still-projection checks for 6DOF rigid-body poses."""

from __future__ import annotations

import json
import unittest

from spatial_assertions import assert_spatial_record

from fluidlib.rigid_body_6dof_guide import (
    SIXDOF_STEPS,
    independent_spatial_panels,
    mode_layout_compare,
    mode_mask_state_frames,
    pose_state_frames,
    residual_bento,
    sixdof_figure_record,
    sixdof_lesson_records,
    sixdof_stages_board,
)
from fluidlib.rigid_body_6dof_sim import (
    compose_rotation_steps,
    identity_rotation,
    orthonormal_residual,
    pose_from_params,
    rotation_from_rpy,
    simulate_rigid_body_6dof,
    sixdof_spatial_record,
)
from scripts.rigid_body_6dof import DOC, observations, report


class RigidBody6DofSimTests(unittest.TestCase):
    def test_identity_and_landmarks(self) -> None:
        res = simulate_rigid_body_6dof(sample_count=4)
        self.assertLess(res["max_orthonormal_residual"], 1e-12)
        self.assertLess(res["mode_mask_error"], 1e-12)
        self.assertLess(res["composition"]["max_orthonormal_residual"], 1e-12)
        self.assertEqual(res["dof"], 6)
        self.assertEqual(len(res["samples_rows"]), 4)

    def test_mode_masks(self) -> None:
        res = simulate_rigid_body_6dof()
        for frame in res["modes"]["translation"]["frames"]:
            self.assertAlmostEqual(frame["params"]["roll"], 0.0, places=12)
            self.assertAlmostEqual(frame["params"]["pitch"], 0.0, places=12)
            self.assertAlmostEqual(frame["params"]["yaw"], 0.0, places=12)
            self.assertEqual(frame["active_dof"], 3)
            self.assertLess(frame["orthonormal_residual"], 1e-12)
        for frame in res["modes"]["rotation"]["frames"]:
            self.assertAlmostEqual(frame["params"]["surge"], 0.0, places=12)
            self.assertAlmostEqual(frame["params"]["sway"], 0.0, places=12)
            self.assertAlmostEqual(frame["params"]["heave"], 0.0, places=12)
            self.assertEqual(frame["active_dof"], 3)
        for frame in res["modes"]["combined"]["frames"]:
            self.assertEqual(frame["active_dof"], 6)

    def test_discrete_composition_keeps_so3(self) -> None:
        pack = compose_rotation_steps([(0.2, -0.1, 0.15)] * 8)
        self.assertLess(pack["max_orthonormal_residual"], 1e-12)
        self.assertAlmostEqual(orthonormal_residual(identity_rotation()), 0.0, places=15)
        r = rotation_from_rpy(0.3, -0.2, 0.4)
        self.assertLess(orthonormal_residual(r), 1e-12)

    def test_pose_round_trip_six_params(self) -> None:
        pose = pose_from_params(0.1, -0.2, 0.3, 0.05, -0.07, 0.09, mode="combined")
        self.assertEqual(set(pose["params"]), {"surge", "sway", "heave", "roll", "pitch", "yaw"})
        self.assertEqual(len(pose["position"]), 3)
        self.assertEqual(len(pose["rotation"]), 3)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_rigid_body_6dof(samples=1)
        with self.assertRaises(ValueError):
            simulate_rigid_body_6dof(samples=9)
        with self.assertRaises(ValueError):
            pose_from_params(0, 0, 0, 0, 0, 0, mode="fly")


class RigidBody6DofGuideTests(unittest.TestCase):
    def test_independent_spatial_panels(self) -> None:
        res = observations()
        panels = independent_spatial_panels(res)
        self.assertEqual(len(panels), 3)
        titles = [p["spatial"]["title"] for p in panels]
        self.assertIn("Translation", titles[0])
        self.assertIn("Rotation", titles[1])
        self.assertIn("Translation + Rotation", titles[2])

    def test_still_records_and_spatial_record(self) -> None:
        self.assertGreaterEqual(len(SIXDOF_STEPS), 4)
        self.assertTrue(sixdof_lesson_records())
        self.assertTrue(sixdof_lesson_records(tabs=True, guide=False))
        self.assertTrue(sixdof_stages_board())
        self.assertTrue(mode_layout_compare())
        self.assertTrue(pose_state_frames())
        self.assertTrue(mode_mask_state_frames())
        self.assertTrue(residual_bento())
        fig = sixdof_figure_record()
        self.assertEqual(set(fig), {"kind", "args"})
        self.assertEqual(fig["kind"], "spatial")
        rec = fig["args"]
        self.assertEqual(rec["dims"], 3)
        self.assertEqual(rec["x_title"], "x (surge)")
        self.assertEqual(rec["z_title"], "z (heave)")
        self.assertEqual(rec["legend_orientation"], "h")
        self.assertNotIn("makimono", fig)
        self.assertEqual({el["type"] for el in rec["elements"]}, {"polyline"})
        names = [el["name"] for el in rec["elements"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(
            {name.split("/")[0] for name in names}, {"Translation", "Rotation", "Translation+Rotation"}
        )
        self.assertIn("Translation/surge", names)
        self.assertIn("Rotation/roll", names)
        self.assertNotIn("Rotation/surge", names)
        self.assertNotIn("Translation/roll", names)
        for el in rec["elements"]:
            self.assertRegex(el["color"], r"^#[0-9a-f]{6}$")
            self.assertIn(el["width"], (5, 6))
            self.assertTrue(all(len(p) == 3 for p in el["points"]))
        self.assertIn("step=4", rec["title"])
        self.assertIn("step=0", sixdof_spatial_record(step=0)["title"])
        with self.assertRaises(ValueError):
            sixdof_spatial_record(step=5)

    def test_doc_report_roundtrip(self) -> None:
        res = observations()
        source = (
            DOC.read_text(encoding="utf-8")
            if DOC.is_file()
            else "# stub\n\n<!-- errors -->\n|\n<!-- /errors -->\n"
        )
        if "<!-- errors -->" not in source:
            self.skipTest("doc template missing")
        text = report(source, res)
        self.assertIn("RᵀR", text)
        self.assertIn("`< 1e-12`", text)


class RigidBody6DofArtifactTests(unittest.TestCase):
    def test_spatial_json_matches_record(self) -> None:
        from scripts.rigid_body_6dof import SPATIAL_JSON

        data = json.loads(SPATIAL_JSON.read_text(encoding="utf-8"))
        assert_spatial_record(self, data, json.loads(json.dumps(sixdof_figure_record(observations()))))


    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.rigid_body_6dof import DOC, observations, report, rich_markdown, template

        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(), res).split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))
        self.assertIn("## 再現手順", DOC.read_text(encoding="utf-8"))
        self.assertIn("```toon", DOC.read_text(encoding="utf-8"))

    def test_rich_export(self):
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.rigid_body_6dof import DOC, observations, rich_markdown

        self.assertEqual(rich_markdown(observations(), toon=toon),
                         DOC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
