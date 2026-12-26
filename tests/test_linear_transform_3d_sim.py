"""Acceptance checks for the 3D linear-transformation animation simulation."""

from __future__ import annotations

import ast
import math
import unittest
from pathlib import Path

from fluidlib import linear_transform_3d_guide as guide
from fluidlib.linear_transform_3d_sim import (
    BIRD_FACES,
    BIRD_VERTICES,
    GUIDE_PAIRS,
    SCENARIO_ORDER,
    SCENARIOS,
    SOURCE_URL,
    apply_matrix,
    bird_mesh,
    bounding_box,
    depth_shear,
    determinant,
    diagonal,
    effective_rank,
    frame_state,
    matmul,
    orientation,
    rotation_x,
    rotation_y,
    rotation_z,
    scenario_events,
    scenario_matrix,
    scenario_parameter,
    scenario_spatial_record,
    signed_volume,
    simulate_linear_transform_3d,
    simulate_scenario,
    transform_vertices,
)

ROOT = Path(__file__).resolve().parents[1]
PI = math.pi
EXPECTED = (
    "yaw", "roll", "pitch", "depth_shear", "volume_fixed",
    "uniform_scale", "reflection_x", "reflection_y", "onto_plane", "onto_line",
)
CUBE = (
    (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 1.0, 1.0), (0.0, 1.0, 1.0),
)


def _dist(a, b):
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def _transpose(m):
    return tuple(tuple(m[j][i] for j in range(3)) for i in range(3))


class LinearAlgebraTests(unittest.TestCase):
    def test_determinant_known_values(self) -> None:
        self.assertEqual(determinant(diagonal(1.0, 1.0, 1.0)), 1.0)
        self.assertEqual(determinant(diagonal(2.0, 3.0, 4.0)), 24.0)
        self.assertEqual(determinant(diagonal(-1.0, 1.0, 1.0)), -1.0)
        self.assertEqual(determinant(depth_shear(3.5)), 1.0)
        self.assertEqual(determinant(((1.0, 2.0, 3.0), (4.0, 5.0, 6.0), (7.0, 8.0, 10.0))), -3.0)

    def test_rotations_are_orthogonal_with_unit_determinant(self) -> None:
        ident = diagonal(1.0, 1.0, 1.0)
        for rot in (rotation_x, rotation_y, rotation_z):
            for theta in (0.0, 0.3, PI / 2, 2.0, PI, -1.1):
                m = rot(theta)
                self.assertAlmostEqual(determinant(m), 1.0, places=12)
                product = matmul(_transpose(m), m)
                for i in range(3):
                    for j in range(3):
                        self.assertAlmostEqual(product[i][j], ident[i][j], places=12)

    def test_rotation_axes_are_fixed_and_quarter_turns_match(self) -> None:
        self.assertEqual(apply_matrix(rotation_x(1.3), (2.0, 0.0, 0.0)), (2.0, 0.0, 0.0))
        self.assertEqual(apply_matrix(rotation_y(1.3), (0.0, 2.0, 0.0)), (0.0, 2.0, 0.0))
        self.assertEqual(apply_matrix(rotation_z(1.3), (0.0, 0.0, 2.0)), (0.0, 0.0, 2.0))
        for got, want in zip(apply_matrix(rotation_z(PI / 2), (1.0, 0.0, 0.0)), (0.0, 1.0, 0.0)):
            self.assertAlmostEqual(got, want, places=12)
        for got, want in zip(apply_matrix(rotation_y(PI / 2), (1.0, 0.0, 0.0)), (0.0, 0.0, -1.0)):
            self.assertAlmostEqual(got, want, places=12)
        for got, want in zip(apply_matrix(rotation_x(PI / 2), (0.0, 1.0, 0.0)), (0.0, 0.0, 1.0)):
            self.assertAlmostEqual(got, want, places=12)

    def test_depth_shear_moves_x_with_z_only(self) -> None:
        self.assertEqual(depth_shear(0.5), ((1.0, 0.0, 0.5), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)))
        self.assertEqual(apply_matrix(depth_shear(0.5), (1.0, 2.0, 4.0)), (3.0, 2.0, 4.0))

    def test_transform_vertices_matches_pointwise(self) -> None:
        m = rotation_y(0.7)
        out = transform_vertices(m, CUBE)
        self.assertEqual(len(out), len(CUBE))
        for p, q in zip(CUBE, out):
            self.assertEqual(q, apply_matrix(m, p))

    def test_effective_rank_cases(self) -> None:
        self.assertEqual(effective_rank(diagonal(1.0, 1.0, 1.0)), 3)
        self.assertEqual(effective_rank(rotation_x(0.4)), 3)
        self.assertEqual(effective_rank(diagonal(1.0, 1.0, 0.0)), 2)
        self.assertEqual(effective_rank(diagonal(0.0, 1.0, 1.0)), 2)
        self.assertEqual(effective_rank(diagonal(1.0, 0.0, 0.0)), 1)
        self.assertEqual(effective_rank(((1.0, 2.0, 3.0), (2.0, 4.0, 6.0), (3.0, 6.0, 9.0))), 1)
        self.assertEqual(effective_rank(((1.0, 0.0, 1.0), (0.0, 1.0, 1.0), (1.0, 1.0, 2.0))), 2)
        self.assertEqual(effective_rank(diagonal(0.0, 0.0, 0.0)), 0)
        self.assertEqual(effective_rank(diagonal(1e6, 1e6, 1e-9)), 2)

    def test_orientation_labels(self) -> None:
        self.assertEqual(orientation(1.0), "preserving")
        self.assertEqual(orientation(-0.5), "reversing")
        self.assertEqual(orientation(0.0), "collapsed")
        self.assertEqual(orientation(1e-13), "collapsed")
        self.assertEqual(orientation(-1e-13), "collapsed")
        self.assertEqual(orientation(1e-6, eps=1e-9), "preserving")


class MeshTests(unittest.TestCase):
    def test_bird_mesh_is_deterministic_and_spans_three_axes(self) -> None:
        mesh = bird_mesh()
        self.assertEqual(mesh["vertices"], BIRD_VERTICES)
        self.assertEqual(mesh["vertex_count"], 8)
        self.assertEqual(mesh["face_count"], 12)
        self.assertEqual(len(mesh["vertex_names"]), 8)
        box = bounding_box(BIRD_VERTICES)
        for extent in box["extents"]:
            self.assertGreater(extent, 0.5)
        self.assertEqual(bird_mesh(), mesh)

    def test_bird_mesh_is_closed_and_outward_oriented(self) -> None:
        edges = {}
        for face in BIRD_FACES:
            for a, b in zip(face, face[1:] + face[:1]):
                edges[(a, b)] = edges.get((a, b), 0) + 1
        self.assertTrue(all(count == 1 for count in edges.values()))
        self.assertTrue(all((b, a) in edges for a, b in edges))
        self.assertAlmostEqual(signed_volume(BIRD_VERTICES, BIRD_FACES), 1.8025, places=12)

    def test_bounding_box_centroid_and_span(self) -> None:
        box = bounding_box(CUBE)
        self.assertEqual(box["min"], (0.0, 0.0, 0.0))
        self.assertEqual(box["max"], (1.0, 1.0, 1.0))
        self.assertEqual(box["extents"], (1.0, 1.0, 1.0))
        self.assertEqual(box["centroid"], (0.5, 0.5, 0.5))
        self.assertAlmostEqual(box["span"], math.sqrt(3.0), places=12)
        single = bounding_box([(2.0, 3.0, 4.0)])
        self.assertEqual(single["extents"], (0.0, 0.0, 0.0))
        self.assertEqual(single["span"], 0.0)

    def test_frame_state_volume_scales_with_determinant(self) -> None:
        base = signed_volume(BIRD_VERTICES, BIRD_FACES)
        for m in (rotation_z(0.8), diagonal(2.0, 3.0, 0.5), diagonal(-1.0, 1.0, 1.0), depth_shear(2.0)):
            state = frame_state(m)
            self.assertAlmostEqual(state["signed_volume"], determinant(m) * base, places=12)
            self.assertEqual(state["abs_det"], abs(state["det"]))

    def test_frame_state_without_faces_has_no_volume(self) -> None:
        state = frame_state(diagonal(1.0, 1.0, 1.0), CUBE, None)
        self.assertNotIn("signed_volume", state)
        self.assertEqual(state["bbox"], (1.0, 1.0, 1.0))


class ScenarioTests(unittest.TestCase):
    def test_ten_scenarios_in_video_order(self) -> None:
        self.assertEqual(SCENARIO_ORDER, EXPECTED)
        self.assertEqual(set(SCENARIOS), set(EXPECTED))
        self.assertEqual(
            [SCENARIOS[name]["label"] for name in EXPECTED],
            ["Yaw", "Roll", "Pitch", "Depth shear", "Volume fixed", "Uniform scale",
             "X-Reflection", "Y-Reflection", "Onto a plane", "Onto a line"],
        )
        self.assertEqual(GUIDE_PAIRS, (
            ("yaw", "roll"), ("pitch", "depth_shear"), ("volume_fixed", "uniform_scale"),
            ("reflection_x", "reflection_y"), ("onto_plane", "onto_line"),
        ))
        self.assertEqual(SOURCE_URL, "https://x.com/mathelirium/status/2136819445154603510")

    def test_scenario_matrices_match_formulas(self) -> None:
        for u in (0.0, 0.25, 0.5, 0.75, 1.0):
            self.assertEqual(scenario_matrix("yaw", u), rotation_y(PI * u))
            self.assertEqual(scenario_matrix("roll", u), rotation_x(PI * u))
            self.assertEqual(scenario_matrix("pitch", u), rotation_z(PI * u))
            self.assertEqual(scenario_matrix("depth_shear", u), depth_shear(u))
            s = 1.0 + u
            self.assertEqual(scenario_matrix("volume_fixed", u), diagonal(s, 1.0 / (s * s), s))
            self.assertEqual(scenario_matrix("uniform_scale", u), diagonal(s, s, s))
            a = 1.0 - 2.0 * u
            self.assertEqual(scenario_matrix("reflection_x", u), diagonal(a, 1.0, 1.0))
            self.assertEqual(scenario_matrix("reflection_y", u), diagonal(1.0, a, 1.0))
            b = 1.0 - u
            self.assertEqual(scenario_matrix("onto_plane", u), diagonal(1.0, 1.0, b))
            self.assertEqual(scenario_matrix("onto_line", u), diagonal(1.0, b, b))

    def test_every_scenario_starts_at_identity(self) -> None:
        ident = diagonal(1.0, 1.0, 1.0)
        for name in EXPECTED:
            m = scenario_matrix(name, 0.0)
            for i in range(3):
                for j in range(3):
                    self.assertAlmostEqual(m[i][j], ident[i][j], places=12, msg=name)

    def test_parameter_endpoints(self) -> None:
        self.assertAlmostEqual(scenario_parameter("yaw", 1.0), PI, places=12)
        self.assertEqual(scenario_parameter("depth_shear", 1.0), 1.0)
        self.assertEqual(scenario_parameter("uniform_scale", 1.0), 2.0)
        self.assertEqual(scenario_parameter("reflection_x", 0.5), 0.0)
        self.assertEqual(scenario_parameter("reflection_y", 1.0), -1.0)
        self.assertEqual(scenario_parameter("onto_plane", 1.0), 0.0)
        self.assertEqual(scenario_parameter("onto_line", 1.0), 0.0)

    def test_determinant_identities_along_each_scenario(self) -> None:
        for name in ("yaw", "roll", "pitch", "depth_shear", "volume_fixed"):
            run = simulate_scenario(name, sample_count=13)
            self.assertTrue(run["det_preserved"], name)
            for row in run["samples"]:
                self.assertAlmostEqual(row["det"], 1.0, places=12, msg=name)
        run = simulate_scenario("uniform_scale", sample_count=13)
        for row in run["samples"]:
            self.assertAlmostEqual(row["det"], row["parameter"] ** 3, places=12)
        self.assertAlmostEqual(run["final"]["det"], 8.0, places=12)
        for name in ("reflection_x", "reflection_y", "onto_plane"):
            run = simulate_scenario(name, sample_count=13)
            for row in run["samples"]:
                self.assertAlmostEqual(row["det"], row["parameter"], places=12, msg=name)
        run = simulate_scenario("onto_line", sample_count=13)
        for row in run["samples"]:
            self.assertAlmostEqual(row["det"], row["parameter"] ** 2, places=12)

    def test_rotations_preserve_pairwise_distances(self) -> None:
        for name in ("yaw", "roll", "pitch"):
            run = simulate_scenario(name, sample_count=7)
            base = run["samples"][0]["vertices"]
            for row in run["samples"]:
                pts = row["vertices"]
                for i in range(len(pts)):
                    for j in range(i + 1, len(pts)):
                        self.assertAlmostEqual(_dist(pts[i], pts[j]), _dist(base[i], base[j]), places=12)

    def test_reflections_flip_orientation_through_collapse(self) -> None:
        for name, axis in (("reflection_x", 0), ("reflection_y", 1)):
            run = simulate_scenario(name, sample_count=9)
            labels = [row["orientation"] for row in run["samples"]]
            self.assertEqual(labels, ["preserving"] * 4 + ["collapsed"] + ["reversing"] * 4)
            mid = run["samples"][4]
            self.assertEqual(mid["effective_rank"], 2)
            self.assertEqual(mid["bbox"][axis], 0.0)
            self.assertTrue(run["orientation_flipped"])
            self.assertTrue(run["collapsed_seen"])
            self.assertEqual(run["final"]["det"], -1.0)
            start, end = run["samples"][0]["vertices"], run["samples"][-1]["vertices"]
            for p, q in zip(start, end):
                self.assertAlmostEqual(q[axis], -p[axis], places=12)
                for other in range(3):
                    if other != axis:
                        self.assertAlmostEqual(q[other], p[other], places=12)
            self.assertAlmostEqual(run["samples"][-1]["signed_volume"], -run["base_signed_volume"], places=12)

    def test_projections_drop_rank(self) -> None:
        plane = simulate_scenario("onto_plane")
        self.assertEqual((plane["rank_initial"], plane["rank_final"]), (3, 2))
        self.assertEqual(plane["final"]["orientation"], "collapsed")
        self.assertEqual(plane["samples"][-1]["bbox"][2], 0.0)
        self.assertGreater(plane["samples"][-1]["bbox"][0], 0.0)
        self.assertGreater(plane["samples"][-1]["bbox"][1], 0.0)
        self.assertFalse(plane["orientation_flipped"])
        line = simulate_scenario("onto_line")
        self.assertEqual((line["rank_initial"], line["rank_final"]), (3, 1))
        self.assertEqual(line["min_rank"], 1)
        self.assertEqual(line["samples"][-1]["bbox"][1], 0.0)
        self.assertEqual(line["samples"][-1]["bbox"][2], 0.0)
        self.assertGreater(line["samples"][-1]["bbox"][0], 0.0)
        for row in line["samples"][-1]["vertices"]:
            self.assertEqual((row[1], row[2]), (0.0, 0.0))

    def test_volume_fixed_keeps_volume_while_uniform_scale_grows(self) -> None:
        fixed = simulate_scenario("volume_fixed")
        base = fixed["base_signed_volume"]
        for row in fixed["samples"]:
            self.assertAlmostEqual(row["signed_volume"], base, places=12)
        end = fixed["samples"][-1]
        self.assertAlmostEqual(end["parameter"], 2.0)
        start = fixed["samples"][0]
        self.assertAlmostEqual(end["bbox"][0], 2.0 * start["bbox"][0], places=12)
        self.assertAlmostEqual(end["bbox"][1], 0.25 * start["bbox"][1], places=12)
        scaled = simulate_scenario("uniform_scale")
        self.assertAlmostEqual(scaled["samples"][-1]["signed_volume"], 8.0 * base, places=12)
        self.assertAlmostEqual(scaled["samples"][-1]["span"], 2.0 * scaled["samples"][0]["span"], places=12)

    def test_depth_shear_changes_x_extent_only_through_depth(self) -> None:
        run = simulate_scenario("depth_shear")
        start, end = run["samples"][0], run["samples"][-1]
        self.assertEqual(start["bbox"][1:], end["bbox"][1:])
        for p, q in zip(start["vertices"], end["vertices"]):
            self.assertAlmostEqual(q[0], p[0] + p[2], places=12)
            self.assertEqual((q[1], q[2]), (p[1], p[2]))
        self.assertTrue(run["det_preserved"])

    def test_events_are_analytic(self) -> None:
        self.assertEqual(scenario_events("yaw"), ())
        self.assertEqual(scenario_events("reflection_x")[0]["progress"], 0.5)
        even = simulate_scenario("reflection_y", sample_count=8)
        self.assertFalse(even["events"][0]["sampled"])
        self.assertFalse(even["collapsed_seen"])
        self.assertTrue(even["orientation_flipped"])
        odd = simulate_scenario("reflection_y", sample_count=9)
        self.assertTrue(odd["events"][0]["sampled"])
        self.assertEqual(simulate_scenario("onto_plane")["events"][0]["rank_at_event"], 2)
        self.assertEqual(simulate_scenario("onto_line")["events"][0]["rank_at_event"], 1)


class TrajectoryTests(unittest.TestCase):
    def test_samples_are_numbered_and_timed(self) -> None:
        for name in EXPECTED:
            run = simulate_scenario(name, sample_count=6, duration=2.0)
            rows = run["samples"]
            self.assertEqual(len(rows), 6)
            self.assertEqual([row["step"] for row in rows], list(range(6)))
            times = [row["t"] for row in rows]
            self.assertEqual(times[0], 0.0)
            self.assertAlmostEqual(times[-1], 2.0)
            self.assertTrue(all(times[i + 1] > times[i] for i in range(len(times) - 1)))
            self.assertIsNone(rows[0]["rate"])
            for row in rows[1:]:
                self.assertAlmostEqual(row["rate"], 2.5)

    def test_sample_telemetry_fields(self) -> None:
        row = simulate_scenario("pitch")["samples"][3]
        for key in ("matrix", "det", "abs_det", "effective_rank", "orientation", "bbox",
                    "centroid", "span", "vertices", "signed_volume", "parameter", "progress"):
            self.assertIn(key, row)
        self.assertEqual(len(row["bbox"]), 3)
        self.assertEqual(len(row["centroid"]), 3)
        self.assertEqual(len(row["vertices"]), len(BIRD_VERTICES))
        self.assertIn(row["orientation"], ("preserving", "reversing", "collapsed"))

    def test_linear_maps_keep_origin_centroid_fixed_for_bird(self) -> None:
        run = simulate_scenario("uniform_scale")
        c0 = run["samples"][0]["centroid"]
        for row in run["samples"]:
            for got, want in zip(row["centroid"], (row["parameter"] * c for c in c0)):
                self.assertAlmostEqual(got, want, places=12)

    def test_all_scenarios_run(self) -> None:
        data = simulate_linear_transform_3d(sample_count=5)
        self.assertEqual(data["scenario_order"], EXPECTED)
        self.assertEqual(tuple(data["scenarios"]), EXPECTED)
        self.assertEqual([row["scenario"] for row in data["summary"]], list(EXPECTED))
        self.assertEqual(data["source"], SOURCE_URL)
        self.assertFalse(data["animation_played"])
        for run in data["scenarios"].values():
            self.assertTrue(run["volume_scales_with_det"], run["scenario"])
            self.assertEqual(run["mesh"], "bird")

    def test_custom_vertex_cloud(self) -> None:
        data = simulate_linear_transform_3d(sample_count=3, vertices=CUBE)
        for run in data["scenarios"].values():
            self.assertEqual(run["mesh"], "custom")
            self.assertEqual(run["vertex_count"], 8)
            self.assertNotIn("signed_volume", run["samples"][0])
        line = simulate_scenario("onto_line", vertices=[(1.0, 2.0, 3.0), (-1.0, 0.5, -2.0)])
        self.assertEqual(line["samples"][-1]["vertices"], ((1.0, 0.0, 0.0), (-1.0, 0.0, 0.0)))
        tet = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        faces = ((0, 2, 1), (0, 1, 3), (0, 3, 2), (1, 2, 3))
        run = simulate_scenario("uniform_scale", vertices=tet, faces=faces)
        self.assertAlmostEqual(run["base_signed_volume"], 1.0 / 6.0, places=12)
        self.assertTrue(run["volume_scales_with_det"])

    def test_determinism(self) -> None:
        self.assertEqual(simulate_linear_transform_3d(), simulate_linear_transform_3d())

    def test_spatial_record(self) -> None:
        record = scenario_spatial_record(simulate_scenario("roll"))
        self.assertEqual(len(record["elements"]), 3)
        self.assertIn("Roll", record["title"])
        self.assertEqual(len(scenario_spatial_record()["elements"]), 3)


class InputValidationTests(unittest.TestCase):
    def test_rejects_bad_scenarios_and_progress(self) -> None:
        for bad in ("spin", "", None, 3):
            with self.assertRaises(ValueError):
                simulate_scenario(bad)
        for bad in (-0.1, 1.1, math.nan, math.inf, True, "0.5"):
            with self.assertRaises(ValueError):
                scenario_matrix("yaw", bad)

    def test_rejects_bad_counts_and_durations(self) -> None:
        for bad in (1, 0, -3, 2.5, True):
            with self.assertRaises(ValueError):
                simulate_scenario("yaw", sample_count=bad)
            with self.assertRaises(ValueError):
                simulate_linear_transform_3d(sample_count=bad)
        for bad in (0.0, -1.0, math.nan):
            with self.assertRaises(ValueError):
                simulate_scenario("yaw", duration=bad)
        with self.assertRaises(ValueError):
            simulate_scenario("yaw", eps=-1.0)

    def test_rejects_bad_geometry(self) -> None:
        for bad_point in ((1.0, 2.0), (1.0, 2.0, 3.0, 4.0), (1.0, math.nan, 0.0), "abc", 5):
            with self.assertRaises(ValueError):
                apply_matrix(diagonal(1.0, 1.0, 1.0), bad_point)
        for bad_matrix in (((1.0, 0.0), (0.0, 1.0)), "abc", None, ((1.0, 0.0, 0.0),) * 2):
            with self.assertRaises(ValueError):
                determinant(bad_matrix)
        with self.assertRaises(ValueError):
            bounding_box([])
        with self.assertRaises(ValueError):
            transform_vertices(diagonal(1.0, 1.0, 1.0), 4)
        with self.assertRaises(ValueError):
            simulate_scenario("yaw", faces=BIRD_FACES)
        for bad_faces in (((0, 1),), ((0, 1, 99),), ((0, 1, -1),), ((0, 1, True),), ((0, 1, 1.0),)):
            with self.assertRaises(ValueError):
                signed_volume(CUBE, bad_faces)
        with self.assertRaises(ValueError):
            rotation_x(math.inf)
        with self.assertRaises(ValueError):
            depth_shear(math.nan)


class GuideTests(unittest.TestCase):
    def test_pair_comparisons_follow_video_pairs(self) -> None:
        records = guide.pair_comparisons()
        self.assertEqual(len(records), 5)
        titles = [record["compare"]["title"] for record in records]
        self.assertEqual(titles, [
            "Yaw | Roll", "Pitch | Depth shear", "Volume fixed | Uniform scale",
            "X-Reflection | Y-Reflection", "Onto a plane | Onto a line",
        ])
        labels = [[side["label"] for side in record["compare"]["sides"]] for record in records]
        self.assertEqual(labels[-1], ["Onto a plane", "Onto a line"])
        verdicts = [side["verdict"] for side in records[-1]["compare"]["sides"]]
        self.assertEqual(verdicts, ["collapsed", "collapsed"])
        flip = [side["verdict"] for side in records[3]["compare"]["sides"]]
        self.assertEqual(flip, ["reversing", "reversing"])

    def test_single_pair_and_unknown_pair(self) -> None:
        record = guide.pair_comparison("volume_fixed", "uniform_scale")
        self.assertEqual(record[0]["compare"]["title"], "Volume fixed | Uniform scale")
        with self.assertRaises(ValueError):
            guide.pair_comparison("yaw", "spin")

    def test_summary_rows_and_cards(self) -> None:
        rows = guide.summary_rows()
        self.assertEqual([row["scenario"] for row in rows], list(EXPECTED))
        by_name = {row["scenario"]: row for row in rows}
        self.assertEqual(by_name["uniform_scale"]["det_final"], 8.0)
        self.assertEqual(by_name["onto_plane"]["rank_final"], 2)
        self.assertEqual(by_name["onto_line"]["rank_final"], 1)
        self.assertTrue(by_name["reflection_x"]["orientation_flipped"])
        self.assertTrue(by_name["yaw"]["det_preserved"])
        cards = guide.summary_cards()
        self.assertEqual(len(cards[0]["card-board"]["cards"]), 10)
        self.assertEqual(len(guide.lesson_records()), 1)
        summary = guide.guide_summary()
        self.assertEqual(summary["source"], SOURCE_URL)
        self.assertEqual(len(summary["pairs"]), 5)
        self.assertFalse(summary["animation_played"])


class StdlibOnlyTests(unittest.TestCase):
    def test_new_modules_import_only_stdlib_and_fluidlib(self) -> None:
        import sys
        allowed = set(sys.stdlib_module_names) | {"fluidlib", "__future__"}
        for rel in ("fluidlib/linear_transform_3d_sim.py", "fluidlib/linear_transform_3d_guide.py"):
            tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertIn(alias.name.split(".")[0], allowed, rel)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    self.assertIn(node.module.split(".")[0], allowed, rel)


if __name__ == "__main__":
    unittest.main()
