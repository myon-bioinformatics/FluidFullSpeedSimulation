"""Acceptance checks for the 2D Jacobian area-folding simulation."""

from __future__ import annotations

import math
import unittest

from fluidlib import jacobian_fold_guide as guide
from fluidlib.jacobian_fold_sim import (
    SOURCE_URL,
    envelope_residual,
    fold_curve_point,
    fold_image_point,
    fold_map,
    jacobian,
    jacobian_determinant,
    leg_fold_crossings,
    local_state,
    loop_spatial_record,
    orientation,
    parallelogram,
    simulate_closed_loop,
    simulate_grid_deformation,
    tangent_basis,
)

SQRT_HALF = math.sqrt(0.5)


class JacobianFoldLocalTests(unittest.TestCase):
    def test_map_and_jacobian(self) -> None:
        self.assertEqual(fold_map(1.0, 1.0), (2.0, 1.0))
        self.assertEqual(fold_map(1.5, 1.0), (3.25, 1.5))
        self.assertEqual(fold_map(1.0, 2.0), (3.0, 2.0))
        self.assertEqual(fold_map(0.5, 3.0), (3.25, 1.5))
        self.assertEqual(jacobian(1.5, 1.0), ((3.0, 1.0), (1.0, 1.5)))
        self.assertEqual(jacobian(0.5, 3.0), ((1.0, 1.0), (3.0, 0.5)))

    def test_jacobian_matches_finite_differences(self) -> None:
        h = 1e-6
        for x, y in ((1.0, 1.0), (0.5, 3.0), (-0.7, 0.2)):
            (a, b), (c, d) = jacobian(x, y)
            ux1, vx1 = fold_map(x + h, y)
            ux0, vx0 = fold_map(x - h, y)
            uy1, vy1 = fold_map(x, y + h)
            uy0, vy0 = fold_map(x, y - h)
            self.assertAlmostEqual((ux1 - ux0) / (2 * h), a, places=7)
            self.assertAlmostEqual((vx1 - vx0) / (2 * h), c, places=7)
            self.assertAlmostEqual((uy1 - uy0) / (2 * h), b, places=7)
            self.assertAlmostEqual((vy1 - vy0) / (2 * h), d, places=7)

    def test_key_points_determinant_area_and_orientation(self) -> None:
        expected = (
            (1.0, 1.0, 1.0, 1.0, "preserved"),
            (1.5, 1.0, 3.5, 3.5, "preserved"),
            (1.0, 2.0, 0.0, 0.0, "singular"),
            (0.5, 3.0, -2.5, 2.5, "flipped"),
            (SQRT_HALF, 1.0, 0.0, 0.0, "singular"),
        )
        for x, y, det, area, state in expected:
            with self.subTest(point=(x, y)):
                row = local_state(x, y)
                self.assertAlmostEqual(row["det_j"], det, places=12)
                self.assertAlmostEqual(row["area_scale"], area, places=12)
                self.assertEqual(row["orientation"], state)
                self.assertAlmostEqual(jacobian_determinant(x, y), det, places=12)

    def test_orientation_threshold(self) -> None:
        self.assertEqual(orientation(1e-13), "singular")
        self.assertEqual(orientation(-1e-13), "singular")
        self.assertEqual(orientation(1e-6), "preserved")
        self.assertEqual(orientation(-1e-6), "flipped")
        self.assertEqual(orientation(1e-6, eps=1e-3), "singular")

    def test_tangent_basis_and_parallelogram(self) -> None:
        basis = tangent_basis(1.5, 1.0)
        self.assertEqual(basis["e_x"], (3.0, 1.0))
        self.assertEqual(basis["e_y"], (1.0, 1.5))
        self.assertEqual((basis["e_x_color"], basis["e_y_color"]), ("red", "blue"))
        para = parallelogram(1.0, 1.0, step=0.1)
        self.assertEqual(para["origin"], (2.0, 1.0))
        for got, want in zip(para["vertices"], ((2.0, 1.0), (2.2, 1.1), (2.3, 1.2), (2.1, 1.1))):
            self.assertAlmostEqual(got[0], want[0], places=12)
            self.assertAlmostEqual(got[1], want[1], places=12)
        flipped = parallelogram(0.5, 3.0, step=0.2)
        self.assertAlmostEqual(flipped["signed_area"], -0.1, places=12)
        self.assertAlmostEqual(flipped["area"], 0.1, places=12)
        # Shoelace area equals h² |det J|.
        verts = flipped["vertices"]
        shoelace = 0.5 * sum(
            verts[i][0] * verts[(i + 1) % 4][1] - verts[(i + 1) % 4][0] * verts[i][1]
            for i in range(4)
        )
        self.assertAlmostEqual(shoelace, flipped["signed_area"], places=12)
        collapsed = parallelogram(1.0, 2.0)
        self.assertEqual(collapsed["area"], 0.0)

    def test_fold_curve_image_and_envelope(self) -> None:
        for x in (-1.5, -0.5, 0.0, SQRT_HALF, 1.0, 2.0):
            with self.subTest(x=x):
                px, py = fold_curve_point(x)
                self.assertEqual(jacobian_determinant(px, py), 0.0)
                u, v = fold_image_point(x)
                mu, mv = fold_map(px, py)
                self.assertAlmostEqual(mu, u, places=12)
                self.assertAlmostEqual(mv, v, places=12)
                self.assertAlmostEqual(envelope_residual(u, v), 0.0, places=12)
        self.assertEqual(fold_image_point(1.0), (3.0, 2.0))
        self.assertNotEqual(envelope_residual(2.0, 1.0), 0.0)


class JacobianFoldLoopTests(unittest.TestCase):
    def setUp(self) -> None:
        self.res = simulate_closed_loop()

    def test_keypoints_follow_video_order(self) -> None:
        keys = self.res["keypoints"]
        self.assertEqual(
            [row["label"] for row in keys],
            ["start", "stretch", "first_fold", "flipped", "second_fold", "return"],
        )
        self.assertEqual(
            [row["orientation"] for row in keys],
            ["preserved", "preserved", "singular", "flipped", "singular", "preserved"],
        )
        self.assertAlmostEqual(keys[1]["area_scale"], 3.5, places=12)
        self.assertAlmostEqual(keys[3]["det_j"], -2.5, places=12)
        self.assertAlmostEqual(keys[3]["area_scale"], 2.5, places=12)
        self.assertAlmostEqual(keys[4]["x"], SQRT_HALF, places=15)
        self.assertEqual(keys[4]["y"], 1.0)
        for row in keys:
            for field in ("t", "x", "y", "u", "v", "J", "det_j", "area_scale", "orientation", "parallelogram"):
                self.assertIn(field, row)
        self.assertTrue(self.res["closed"])
        self.assertTrue(self.res["orientation_reversed"])
        self.assertEqual(self.res["source"], SOURCE_URL)
        self.assertFalse(self.res["animation_played"])

    def test_samples_record_every_step(self) -> None:
        samples = self.res["samples"]
        self.assertEqual(len(samples), 5 * 8 + 1)
        self.assertEqual(samples[0]["t"], 0.0)
        self.assertEqual(samples[-1]["t"], 1.0)
        ts = [row["t"] for row in samples]
        self.assertEqual(ts, sorted(ts))
        for row in samples:
            for field in ("t", "x", "y", "u", "v", "J", "det_j", "area_scale", "orientation", "parallelogram"):
                self.assertIn(field, row)
            self.assertAlmostEqual(row["area_scale"], abs(row["det_j"]), places=15)
        counts = self.res["orientation_counts"]
        self.assertEqual(sum(counts.values()), len(samples))
        self.assertGreater(counts["flipped"], 0)
        self.assertEqual(counts["singular"], 2)

    def test_exact_fold_crossings(self) -> None:
        events = self.res["fold_crossings"]
        self.assertEqual(self.res["fold_crossing_count"], 2)
        first, second = events
        self.assertEqual((first["from"], first["to"]), ("stretch", "first_fold"))
        self.assertEqual(first["waypoint"], "first_fold")
        self.assertAlmostEqual(first["x"], 1.0, places=12)
        self.assertAlmostEqual(first["y"], 2.0, places=12)
        self.assertAlmostEqual(first["t"], 0.4, places=12)
        self.assertEqual((second["from"], second["to"]), ("flipped", "second_fold"))
        self.assertEqual(second["waypoint"], "second_fold")
        self.assertAlmostEqual(second["x"], SQRT_HALF, places=12)
        self.assertAlmostEqual(second["y"], 1.0, places=12)
        self.assertAlmostEqual(second["t"], 0.8, places=12)
        for event in events:
            self.assertAlmostEqual(event["det_j"], 0.0, places=12)
            self.assertAlmostEqual(event["y"], 2.0 * event["x"] ** 2, places=12)
            self.assertAlmostEqual(event["envelope_residual"], 0.0, places=12)
            self.assertAlmostEqual(event["u"], 3.0 * event["x"] ** 2, places=12)
            self.assertAlmostEqual(event["v"], 2.0 * event["x"] ** 3, places=12)

    def test_interior_crossing_is_solved_exactly(self) -> None:
        # Straight leg from (1, 1) to (0, 3): det = 2(1 − s)² − (1 + 2s) = 2s² − 6s + 1.
        hits = leg_fold_crossings((1.0, 1.0), (0.0, 3.0))
        self.assertEqual(len(hits), 1)
        root = (6.0 - math.sqrt(28.0)) / 4.0
        self.assertAlmostEqual(hits[0]["s"], root, places=12)
        self.assertAlmostEqual(jacobian_determinant(hits[0]["x"], hits[0]["y"]), 0.0, places=12)
        res = simulate_closed_loop(waypoints=[(1.0, 1.0), (0.0, 3.0), (1.0, 1.0)], steps_per_leg=3)
        self.assertEqual(res["fold_crossing_count"], 2)
        self.assertAlmostEqual(res["fold_crossings"][0]["s"], root, places=12)
        self.assertIsNone(res["fold_crossings"][0]["waypoint"])

    def test_leg_through_both_branches_and_tangent(self) -> None:
        # Horizontal leg y = 2 from x = −2 to 2 crosses x = ±1.
        hits = leg_fold_crossings((-2.0, 2.0), (2.0, 2.0))
        self.assertEqual(len(hits), 2)
        self.assertAlmostEqual(hits[0]["x"], -1.0, places=12)
        self.assertAlmostEqual(hits[1]["x"], 1.0, places=12)
        # y = 1 from x = 0 to 1 crosses the fold once, at x = √0.5.
        one = leg_fold_crossings((0.0, 1.0), (1.0, 1.0))
        self.assertEqual(len(one), 1)
        self.assertAlmostEqual(one[0]["x"], SQRT_HALF, places=12)
        # Entirely on the preserved side.
        self.assertEqual(leg_fold_crossings((1.0, 0.0), (2.0, 0.5)), [])
        along = leg_fold_crossings((0.0, 0.0), (0.0, 0.0))
        self.assertTrue(along[0]["along_fold"])

    def test_plain_pair_waypoints_and_determinism(self) -> None:
        res = simulate_closed_loop(waypoints=[(1.0, 1.0), (0.5, 3.0), (1.0, 1.0)])
        self.assertEqual([row["label"] for row in res["keypoints"]], ["p0", "p1", "p2"])
        self.assertEqual(simulate_closed_loop(), self.res)

    def test_spatial_record(self) -> None:
        spatial = loop_spatial_record(self.res)
        self.assertEqual(len(spatial["elements"]), 4)
        self.assertEqual(len(spatial["elements"][0]["points"]), len(self.res["samples"]))
        self.assertIn("second_fold", spatial["anchors"])

    def test_rejects_bad_loop_inputs(self) -> None:
        for kwargs in (
            {"steps_per_leg": 0},
            {"steps_per_leg": 2.5},
            {"steps_per_leg": True},
            {"eps": -1.0},
            {"eps": math.nan},
            {"step": 0.0},
            {"waypoints": [(1.0, 1.0)]},
            {"waypoints": [(1.0, 1.0), (math.inf, 2.0)]},
            {"waypoints": [(1.0, 1.0), (1.0, 2.0, 3.0, 4.0)]},
            {"waypoints": [(1.0, 1.0), ("a", 1.0)]},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_closed_loop(**kwargs)
        with self.assertRaises(ValueError):
            fold_map("1", 1.0)
        with self.assertRaises(ValueError):
            parallelogram(1.0, 1.0, step=-0.1)


class JacobianFoldGridTests(unittest.TestCase):
    def test_anchor_corners(self) -> None:
        anchors = simulate_grid_deformation()["anchors"]
        expected = {
            "lower_left": ((1.0, 1.0), (2.0, 1.0)),
            "lower_right": ((2.0, 1.0), (5.0, 2.0)),
            "upper_left": ((1.0, 2.0), (3.0, 2.0)),
            "upper_right": ((2.0, 2.0), (6.0, 4.0)),
        }
        for name, (domain, image) in expected.items():
            self.assertEqual(anchors[name]["domain"], domain)
            self.assertEqual(anchors[name]["image"], image)
        self.assertEqual(anchors["upper_left"]["orientation"], "singular")
        self.assertEqual(anchors["lower_left"]["orientation"], "preserved")

    def test_horizontal_parabolas_and_vertical_lines(self) -> None:
        res = simulate_grid_deformation()
        self.assertEqual(len(res["horizontal_curves"]), 5)
        self.assertEqual(len(res["vertical_lines"]), 5)
        self.assertTrue(res["all_horizontal_parabolas"])
        self.assertTrue(res["all_vertical_lines"])
        for row in res["horizontal_curves"]:
            self.assertEqual(len(row["image"]), 21)
            y = row["y"]
            for (x, _), (u, v) in zip(row["domain"], row["image"]):
                self.assertAlmostEqual(v, x * y, places=12)
                self.assertAlmostEqual(u, (v / y) ** 2 + y, places=12)
        for row in res["vertical_lines"]:
            x = row["x"]
            images = row["image"]
            # Collinear: constant slope du/dv = 1/x.
            (u0, v0), (u1, v1) = images[0], images[-1]
            for u, v in images:
                self.assertAlmostEqual(u - u0, (v - v0) / x, places=12)
            self.assertAlmostEqual(u1 - u0, (v1 - v0) / x, places=12)

    def test_default_mesh_is_orientation_preserving(self) -> None:
        res = simulate_grid_deformation()
        self.assertEqual(res["cell_counts"], {"preserved": 400, "singular": 0, "flipped": 0})
        self.assertEqual(res["cell_total"], 400)

    def test_mesh_across_the_fold_counts_flipped_cells(self) -> None:
        res = simulate_grid_deformation(x_min=0.0, x_max=1.0, y_min=0.0, y_max=3.0, mesh=30)
        counts = res["cell_counts"]
        self.assertEqual(sum(counts.values()), 900)
        self.assertGreater(counts["preserved"], 0)
        self.assertGreater(counts["flipped"], 0)
        # Area below y = 2x² is preserved; fraction preserved ≈ ∫ 2x² dx / 3 = 2/9.
        self.assertAlmostEqual(counts["preserved"] / 900, 2.0 / 9.0, delta=0.03)
        anchors = res["anchors"]
        self.assertEqual(anchors["lower_left"]["image"], (0.0, 0.0))
        self.assertEqual(anchors["upper_right"]["image"], (4.0, 3.0))

    def test_configurable_bounds(self) -> None:
        res = simulate_grid_deformation(x_min=-2.0, x_max=2.0, y_min=-1.0, y_max=1.0, lines=3, mesh=4)
        self.assertEqual(res["bounds"], {"x_min": -2.0, "x_max": 2.0, "y_min": -1.0, "y_max": 1.0})
        self.assertEqual(len(res["horizontal_curves"]), 3)
        self.assertEqual(res["cell_total"], 16)
        self.assertEqual(simulate_grid_deformation(), simulate_grid_deformation())

    def test_rejects_bad_grid_inputs(self) -> None:
        for kwargs in (
            {"x_min": 2.0, "x_max": 1.0},
            {"x_min": 1.0, "x_max": 1.0},
            {"y_min": 3.0, "y_max": 2.0},
            {"x_max": math.inf},
            {"lines": 1},
            {"samples_per_line": 1},
            {"mesh": 0},
            {"mesh": 2.0},
            {"eps": -1e-9},
        ):
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    simulate_grid_deformation(**kwargs)


class JacobianFoldGuideTests(unittest.TestCase):
    def test_still_projection_helpers(self) -> None:
        self.assertEqual(len(guide.LESSON_STEPS), 4)
        self.assertTrue(guide.lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(guide.keypoint_frames()[0]), ["frames"])
        self.assertEqual(list(guide.orientation_compare()[0]), ["compare"])
        self.assertEqual(list(guide.grid_cards()[0]), ["card-board"])
        blob = str(guide.grid_cards()) + str(guide.keypoint_frames())
        self.assertNotIn("gif", blob)
        self.assertIn("(6, 4)", str(guide.grid_cards()))


if __name__ == "__main__":
    unittest.main()
