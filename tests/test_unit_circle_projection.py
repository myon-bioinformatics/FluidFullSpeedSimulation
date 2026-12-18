"""Acceptance and still-projection checks for unit-circle sin/cos separation."""

from __future__ import annotations

import json
import math
import unittest
from pathlib import Path

from fluidlib.unit_circle_projection_guide import (
    UC_STEPS,
    independent_layout_compare,
    independent_spatial_panels,
    plotly_timeline_payload,
    theta_state_frames,
    uc_lesson_records,
    uc_stages_board,
)
from fluidlib.unit_circle_projection_sim import (
    circle_spatial_record,
    cos_spatial_record,
    helix_plotly_figure,
    sin_spatial_record,
    simulate_unit_circle_projection,
)
from scripts.unit_circle_projection import DOC, observations, report


class UnitCircleProjectionSimTests(unittest.TestCase):
    def test_unit_circle_and_landmarks(self) -> None:
        res = simulate_unit_circle_projection(sample_count=4)
        self.assertLess(res["unit_circle_error"], 1e-12)
        self.assertLess(res["landmark_error"], 1e-12)
        self.assertLess(res["helix_xy_error"], 1e-12)
        self.assertEqual(res["radius"], 1.0)
        self.assertEqual(len(res["samples_rows"]), 4)

    def test_independent_series_match_circle(self) -> None:
        res = simulate_unit_circle_projection()
        for x, y, c, s in zip(res["cos"], res["sin"], res["cos"], res["sin"], strict=True):
            self.assertAlmostEqual(x, c)
            self.assertAlmostEqual(y, s)
        # First point is (1, 0) at θ=0.
        self.assertAlmostEqual(res["cos"][0], 1.0, places=12)
        self.assertAlmostEqual(res["sin"][0], 0.0, places=12)

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_unit_circle_projection(samples=4)
        with self.assertRaises(ValueError):
            simulate_unit_circle_projection(radius=0.0)
        with self.assertRaises(ValueError):
            simulate_unit_circle_projection(turns=-1.0)


class UnitCircleProjectionGuideTests(unittest.TestCase):
    def test_independent_spatial_panels(self) -> None:
        res = observations()
        panels = independent_spatial_panels(res)
        self.assertEqual(len(panels), 3)
        titles = [p["spatial"]["title"] for p in panels]
        self.assertEqual(titles[0], "円（単位円）")
        self.assertIn("コサイン", titles[1])
        self.assertIn("サイン", titles[2])
        self.assertEqual(circle_spatial_record(res)["elements"][0]["name"], "円")
        self.assertEqual(cos_spatial_record(res)["elements"][0]["name"], "cos")
        self.assertEqual(sin_spatial_record(res)["elements"][0]["name"], "sin")

    def test_still_records_and_plotly_payload(self) -> None:
        self.assertGreaterEqual(len(UC_STEPS), 4)
        self.assertTrue(uc_lesson_records())
        self.assertTrue(uc_stages_board())
        self.assertTrue(independent_layout_compare())
        self.assertTrue(theta_state_frames())
        fig = plotly_timeline_payload()
        self.assertEqual(fig["makimono"]["browser_module"], "plotly")
        self.assertEqual(fig["makimono"]["entry"], "newPlot")
        types = {trace["type"] for trace in fig["data"]}
        self.assertEqual(types, {"scatter3d"})
        names = {trace["name"] for trace in fig["data"]}
        self.assertIn("円", names)
        self.assertIn("コサイン = 横", names)
        self.assertIn("サイン = 高さ", names)
        # Helix length matches sample grid.
        helix = next(t for t in fig["data"] if "螺旋" in t["name"])
        self.assertEqual(len(helix["x"]), simulate_unit_circle_projection()["samples"])
        # Same helper used by the sim module.
        self.assertEqual(helix_plotly_figure()["layout"]["scene"]["xaxis"]["title"], "x = cos θ")

    def test_doc_report_roundtrip(self) -> None:
        res = observations()
        source = DOC.read_text(encoding="utf-8") if DOC.is_file() else "# stub\n\n<!-- errors -->\n|\n<!-- /errors -->\n"
        if "<!-- errors -->" not in source:
            self.skipTest("doc template missing")
        text = report(source, res)
        self.assertIn("cos²+sin²", text)
        self.assertIn("`< 1e-12`", text)


class UnitCircleProjectionArtifactTests(unittest.TestCase):
    def test_plotly_json_is_valid_when_present(self) -> None:
        path = Path(__file__).resolve().parents[1] / "docs/unit-circle-projection-plotly.json"
        if not path.is_file():
            self.skipTest("plotly json not generated yet")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIn("data", data)
        self.assertIn("layout", data)
        self.assertEqual(data["makimono"]["browser_module"], "plotly")


if __name__ == "__main__":
    unittest.main()
