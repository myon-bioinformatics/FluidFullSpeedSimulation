"""Acceptance and still-projection checks for unit-circle sin/cos separation."""

from __future__ import annotations

import json
import math
import unittest

from spatial_assertions import assert_spatial_record

from fluidlib.unit_circle_projection_guide import (
    UC_STEPS,
    independent_layout_compare,
    helix_figure_record,
    independent_spatial_panels,
    theta_state_frames,
    uc_lesson_records,
    uc_stages_board,
)
from fluidlib.unit_circle_projection_sim import (
    circle_spatial_record,
    cos_spatial_record,
    helix_spatial_record,
    sin_spatial_record,
    simulate_unit_circle_projection,
)
from scripts.unit_circle_projection import DOC, SPATIAL_JSON, observations, report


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

    def test_still_records_and_spatial_record(self) -> None:
        self.assertGreaterEqual(len(UC_STEPS), 4)
        self.assertTrue(uc_lesson_records())
        self.assertTrue(uc_stages_board())
        self.assertTrue(independent_layout_compare())
        self.assertTrue(theta_state_frames())
        fig = helix_figure_record()
        self.assertEqual(set(fig), {"kind", "args"})
        self.assertEqual(fig["kind"], "spatial")
        rec = fig["args"]
        self.assertEqual(rec["dims"], 3)
        self.assertEqual((rec["x_title"], rec["y_title"], rec["z_title"]), ("x = cos θ", "y = sin θ", "θ"))
        # θ spans 0..4π against radius 1: the box keeps x:y:z = 1:1:1.6, not the data's ~1:1:6.3.
        self.assertEqual(rec["aspect"], {"x": 1, "y": 1, "z": 1.6})
        self.assertEqual(rec["legend_orientation"], "h")
        self.assertNotIn("makimono", fig)
        self.assertEqual({el["type"] for el in rec["elements"]}, {"polyline"})
        names = [el["name"] for el in rec["elements"]]
        self.assertEqual(names, ["螺旋 (cos, sin, θ)", "コサイン = 横", "サイン = 高さ", "円"])
        for el in rec["elements"]:
            self.assertRegex(el["color"], r"^#[0-9a-f]{6}$")
            self.assertIn(el["width"], (3, 4))
            self.assertTrue(all(len(p) == 3 for p in el["points"]))
        pack = simulate_unit_circle_projection()
        helix, floor, wall, ring = (el["points"] for el in helix_spatial_record(pack)["elements"])
        self.assertEqual(helix, [list(p) for p in pack["helix"]])
        self.assertEqual(len(helix), pack["samples"])
        # Floor and wall are the helix's shadows: (cos, 0, θ) and (0, sin, θ).
        self.assertEqual(floor, [[x, 0.0, z] for x, _, z in helix])
        self.assertEqual(wall, [[0.0, y, z] for _, y, z in helix])
        for start, end in zip(ring[0], ring[-1], strict=True):  # closed up to rounding of cos/sin(2π)
            self.assertAlmostEqual(start, end)
        for x, y, z in ring:
            self.assertAlmostEqual(math.hypot(x, y), pack["radius"])
            self.assertEqual(z, 0.0)

    def test_doc_report_roundtrip(self) -> None:
        res = observations()
        source = DOC.read_text(encoding="utf-8") if DOC.is_file() else "# stub\n\n<!-- errors -->\n|\n<!-- /errors -->\n"
        if "<!-- errors -->" not in source:
            self.skipTest("doc template missing")
        text = report(source, res)
        self.assertIn("cos²+sin²", text)
        self.assertIn("`< 1e-12`", text)


class UnitCircleProjectionArtifactTests(unittest.TestCase):
    def test_spatial_json_matches_record(self) -> None:
        data = json.loads(SPATIAL_JSON.read_text(encoding="utf-8"))
        assert_spatial_record(self, data, json.loads(json.dumps(helix_figure_record(observations()))))


    def test_spatial_record_tolerance_rejects_corruption(self) -> None:
        from copy import deepcopy

        expected = json.loads(json.dumps(helix_figure_record(observations())))
        close = deepcopy(expected)
        close["args"]["elements"][0]["points"][0][0] = math.nextafter(1.0, 2.0)
        assert_spatial_record(self, expected, close)
        for corruption in ("coordinate", "nonfinite", "type", "missing", "dimension",
                           "element_order", "metadata"):
            with self.subTest(corruption=corruption):
                candidate = deepcopy(expected)
                elements = candidate["args"]["elements"]
                point = elements[0]["points"][0]
                if corruption == "coordinate":
                    point[0] += 1e-9
                elif corruption == "nonfinite":
                    point[0] = math.nan
                elif corruption == "type":
                    point[0] = True
                elif corruption == "missing":
                    elements[0]["points"].pop()
                elif corruption == "dimension":
                    point.pop()
                elif corruption == "element_order":
                    elements[0], elements[1] = elements[1], elements[0]
                elif corruption == "metadata":
                    elements[0]["color"] = "#000000"
                with self.assertRaises(AssertionError):
                    assert_spatial_record(self, expected, candidate)


if __name__ == "__main__":
    unittest.main()
