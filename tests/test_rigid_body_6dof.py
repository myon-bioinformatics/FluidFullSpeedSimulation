"""Acceptance and still-projection checks for 6DOF rigid-body poses."""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from fluidlib.rigid_body_6dof_guide import (
    SIXDOF_STEPS,
    independent_spatial_panels,
    mode_layout_compare,
    mode_mask_state_frames,
    plotly_timeline_payload,
    pose_state_frames,
    residual_bento,
    sixdof_lesson_records,
    sixdof_stages_board,
)
from fluidlib.rigid_body_6dof_sim import (
    compose_rotation_steps,
    identity_rotation,
    orthonormal_residual,
    pose_from_params,
    rotation_from_rpy,
    sixdof_plotly_figure,
    simulate_rigid_body_6dof,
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

    def test_still_records_and_plotly_payload(self) -> None:
        self.assertGreaterEqual(len(SIXDOF_STEPS), 4)
        self.assertTrue(sixdof_lesson_records())
        self.assertTrue(sixdof_lesson_records(tabs=True, guide=False))
        self.assertTrue(sixdof_stages_board())
        self.assertTrue(mode_layout_compare())
        self.assertTrue(pose_state_frames())
        self.assertTrue(mode_mask_state_frames())
        self.assertTrue(residual_bento())
        fig = plotly_timeline_payload()
        self.assertEqual(fig["makimono"]["browser_module"], "plotly")
        self.assertEqual(fig["makimono"]["entry"], "newPlot")
        self.assertEqual(tuple(fig["makimono"]["panels"]), ("translation", "rotation", "combined"))
        types = {trace["type"] for trace in fig["data"]}
        self.assertEqual(types, {"scatter3d"})
        names = " ".join(trace["name"] for trace in fig["data"])
        self.assertIn("Translation", names)
        self.assertIn("Rotation", names)
        self.assertIn("Translation+Rotation", names)
        self.assertIn("surge", names)
        self.assertIn("roll", names)
        self.assertEqual(
            sixdof_plotly_figure()["layout"]["scene"]["xaxis"]["title"],
            "x (surge)",
        )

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
    def test_plotly_json_is_valid_when_present(self) -> None:
        path = Path(__file__).resolve().parents[1] / "docs/rigid-body-6dof-plotly.json"
        if not path.is_file():
            self.skipTest("plotly json not generated yet")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("data", data)
        self.assertIn("layout", data)
        self.assertEqual(data["makimono"]["browser_module"], "plotly")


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
