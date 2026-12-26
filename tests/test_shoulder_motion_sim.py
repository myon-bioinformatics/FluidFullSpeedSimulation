"""Shoulder kinematics, imaging and EMG simulation and its static guide."""

from __future__ import annotations

import itertools
import math
import unittest

from fluidlib import shoulder_motion_guide as guide
from fluidlib import shoulder_motion_sim as sim
from fluidlib.simulation_model_graph import covered_modules


class PresetTests(unittest.TestCase):
    def test_catalog_lists_five_presets(self) -> None:
        catalog = sim.preset_catalog()
        self.assertEqual([row["preset"] for row in catalog], list(sim.PRESET_ORDER))
        self.assertEqual(sim.PRESET_ORDER, (
            "flexion", "abduction", "external_rotation_1st", "pnf_d1", "pnf_d2",
        ))

    def test_unknown_preset_is_rejected(self) -> None:
        for bad in ("extension", "", None, 3):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                sim.simulate_shoulder_motion(bad)  # type: ignore[arg-type]

    def test_model_graph_registers_module(self) -> None:
        self.assertIn("shoulder_motion_sim", covered_modules())


class CycleTests(unittest.TestCase):
    def test_default_cycle_runs_from_zero_to_6_2_seconds(self) -> None:
        result = sim.simulate_shoulder_motion()
        rows = result["samples"]
        self.assertEqual(result["duration_s"], 6.2)
        self.assertEqual(len(rows), sim.DEFAULT_SAMPLE_COUNT)
        self.assertEqual(rows[0]["time_s"], 0.0)
        self.assertAlmostEqual(rows[-1]["time_s"], 6.2, places=12)
        self.assertEqual([row["step"] for row in rows], list(range(len(rows))))
        times = [row["time_s"] for row in rows]
        self.assertTrue(all(b > a for a, b in itertools.pairwise(times)))
        self.assertTrue(any(row["rate"] for row in rows[1:]))

    def test_raise_then_return_to_rest(self) -> None:
        for preset in sim.PRESET_ORDER:
            with self.subTest(preset=preset):
                result = sim.simulate_shoulder_motion(preset)
                rows = result["samples"]
                self.assertTrue(result["returned_to_rest"])
                self.assertAlmostEqual(result["peak_time_s"], 3.1, places=9)
                self.assertEqual(rows[0]["motion_direction"], "raise")
                self.assertEqual(rows[-1]["motion_direction"], "return")
                phases = [row["phase"] for row in rows]
                self.assertAlmostEqual(phases[0], 0.0, places=12)
                self.assertAlmostEqual(phases[-1], 0.0, places=12)
                self.assertAlmostEqual(max(phases), 1.0, places=12)

    def test_phase_is_symmetric_about_mid_cycle(self) -> None:
        for t in (0.0, 0.7, 1.9, 3.1):
            with self.subTest(t=t):
                self.assertAlmostEqual(sim.motion_phase(t), sim.motion_phase(6.2 - t), places=12)
        self.assertAlmostEqual(sim.motion_phase(3.1), 1.0, places=12)

    def test_custom_duration_and_sample_count(self) -> None:
        result = sim.simulate_shoulder_motion("abduction", duration_s=4.0, sample_count=9)
        self.assertEqual(len(result["samples"]), 9)
        self.assertAlmostEqual(result["samples"][-1]["time_s"], 4.0)
        self.assertAlmostEqual(result["peak_time_s"], 2.0)


class KinematicsTests(unittest.TestCase):
    def test_flexion_reaches_170_degrees(self) -> None:
        result = sim.simulate_shoulder_motion("flexion")
        peak = result["samples"][result["peak_index"]]
        self.assertAlmostEqual(peak["flexion_deg"], 170.0, places=9)
        self.assertAlmostEqual(peak["elevation_deg"], 170.0, places=9)
        self.assertAlmostEqual(peak["abduction_deg"], 0.0, places=9)
        self.assertAlmostEqual(peak["external_rotation_deg"], 62.0, places=9)
        rest = result["samples"][0]
        self.assertAlmostEqual(rest["elevation_deg"], 7.0, places=9)
        self.assertAlmostEqual(rest["external_rotation_deg"], 12.0, places=9)

    def test_abduction_reaches_170_degrees_in_frontal_plane(self) -> None:
        result = sim.simulate_shoulder_motion("abduction")
        peak = result["samples"][result["peak_index"]]
        self.assertAlmostEqual(peak["abduction_deg"], 170.0, places=9)
        self.assertAlmostEqual(peak["flexion_deg"], 0.0, places=9)

    def test_external_rotation_first_keeps_arm_at_side(self) -> None:
        result = sim.simulate_shoulder_motion("external_rotation_1st")
        rows = result["samples"]
        self.assertTrue(all(abs(row["elevation_deg"] - 7.0) < 1e-12 for row in rows))
        self.assertAlmostEqual(max(row["external_rotation_deg"] for row in rows), 70.0, places=9)
        self.assertTrue(all(abs(row["scapular_upward_rotation_deg"] - 14.0) < 1e-12 for row in rows))

    def test_pnf_diagonals_combine_flexion_and_adduction_or_abduction(self) -> None:
        d1 = sim.simulate_shoulder_motion("pnf_d1")
        d2 = sim.simulate_shoulder_motion("pnf_d2")
        p1 = d1["samples"][d1["peak_index"]]
        p2 = d2["samples"][d2["peak_index"]]
        self.assertGreater(p1["flexion_deg"], 90.0)
        self.assertLess(p1["abduction_deg"], 0.0)
        self.assertGreater(p2["flexion_deg"], 0.0)
        self.assertGreater(p2["abduction_deg"], 90.0)
        self.assertGreater(p1["external_rotation_deg"], 12.0)
        self.assertGreater(p2["external_rotation_deg"], 12.0)

    def test_angle_ranges_stay_anatomical(self) -> None:
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset)["samples"]:
                with self.subTest(preset=preset, step=row["step"]):
                    self.assertGreaterEqual(row["elevation_deg"], 0.0)
                    self.assertLessEqual(row["elevation_deg"], 180.0)
                    self.assertGreaterEqual(row["flexion_deg"], -90.0)
                    self.assertLessEqual(row["flexion_deg"], 180.0)
                    self.assertGreaterEqual(row["abduction_deg"], -90.0)
                    self.assertLessEqual(row["abduction_deg"], 180.0)
                    self.assertGreaterEqual(row["external_rotation_deg"], 0.0)
                    self.assertLessEqual(row["external_rotation_deg"], 90.0)
                    self.assertGreaterEqual(row["scapular_upward_rotation_deg"], 0.0)
                    self.assertLessEqual(row["scapular_upward_rotation_deg"], 70.0)

    def test_scapular_kinematics_follow_app_readouts_at_peak_flexion(self) -> None:
        result = sim.simulate_shoulder_motion("flexion")
        peak = result["samples"][result["peak_index"]]
        rest = result["samples"][0]
        self.assertAlmostEqual(rest["scapular_upward_rotation_deg"], 14.0, places=9)
        self.assertAlmostEqual(rest["scapular_internal_rotation_deg"], 25.0, places=9)
        self.assertAlmostEqual(rest["scapular_posterior_tilt_deg"], -12.0, places=9)
        self.assertAlmostEqual(peak["scapular_upward_rotation_deg"], 62.0, places=9)
        self.assertAlmostEqual(peak["scapular_internal_rotation_deg"], 20.0, places=9)
        self.assertAlmostEqual(peak["scapular_posterior_tilt_deg"], 23.0, places=9)

    def test_elevation_increases_monotonically_during_raise(self) -> None:
        rows = sim.simulate_shoulder_motion("flexion")["samples"]
        half = len(rows) // 2
        rising = [row["elevation_deg"] for row in rows[: half + 1]]
        falling = [row["elevation_deg"] for row in rows[half:]]
        self.assertTrue(all(b > a for a, b in itertools.pairwise(rising)))
        self.assertTrue(all(b < a for a, b in itertools.pairwise(falling)))


class RhythmTests(unittest.TestCase):
    def test_peak_flexion_rhythm_is_about_2_7_to_1(self) -> None:
        result = sim.simulate_shoulder_motion("flexion")
        self.assertAlmostEqual(result["peak_scapular_upward_rotation_deg"], 62.0, places=9)
        self.assertAlmostEqual(result["peak_rhythm_ratio"], 170.0 / 62.0, places=12)
        self.assertAlmostEqual(result["peak_rhythm_ratio"], 2.7, delta=0.05)

    def test_ratio_equals_elevation_over_upward_rotation(self) -> None:
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset)["samples"]:
                with self.subTest(preset=preset, step=row["step"]):
                    self.assertAlmostEqual(
                        row["scapulohumeral_rhythm_ratio"],
                        row["elevation_deg"] / row["scapular_upward_rotation_deg"],
                        places=12,
                    )

    def test_glenohumeral_plus_scapular_contribution(self) -> None:
        for row in sim.simulate_shoulder_motion("flexion")["samples"]:
            scapular = row["scapular_upward_rotation_deg"] - sim.REST_SCAPULAR_UPWARD_ROTATION_DEG
            self.assertAlmostEqual(row["glenohumeral_elevation_deg"] + scapular, row["elevation_deg"], places=12)

    def test_ratio_undefined_for_zero_upward_rotation(self) -> None:
        self.assertIsNone(sim.scapulohumeral_rhythm_ratio(30.0, 0.0))
        self.assertAlmostEqual(sim.scapulohumeral_rhythm_ratio(60.0, 30.0), 2.0)

    def test_reduced_upward_rotation_raises_rhythm_ratio(self) -> None:
        normal = sim.simulate_shoulder_motion("flexion")
        reduced = sim.simulate_shoulder_motion("flexion", upward_rotation_scale=0.5)
        self.assertGreater(reduced["peak_rhythm_ratio"], normal["peak_rhythm_ratio"])
        self.assertAlmostEqual(reduced["peak_scapular_upward_rotation_deg"], 14.0 + 0.5 * 48.0, places=9)


class ClearanceTests(unittest.TestCase):
    def test_healthy_cycle_does_not_impinge(self) -> None:
        for preset in sim.PRESET_ORDER:
            with self.subTest(preset=preset):
                result = sim.simulate_shoulder_motion(preset)
                self.assertFalse(result["impingement_detected"])
                self.assertEqual(result["impingement_sample_count"], 0)
                self.assertGreater(result["min_subacromial_clearance_mm"], sim.DEFAULT_IMPINGEMENT_THRESHOLD_MM)

    def test_rest_clearance_is_reference_value(self) -> None:
        rest = sim.simulate_shoulder_motion("flexion")["samples"][0]
        self.assertAlmostEqual(rest["subacromial_clearance_mm"], sim.REST_SUBACROMIAL_CLEARANCE_MM, places=9)

    def test_mid_range_narrows_the_subacromial_space(self) -> None:
        rows = sim.simulate_shoulder_motion("flexion")["samples"]
        mid = min(rows, key=lambda row: abs(row["elevation_deg"] - 80.0))
        peak = rows[len(rows) // 2]
        self.assertLess(mid["subacromial_clearance_mm"], rows[0]["subacromial_clearance_mm"])
        self.assertGreater(peak["subacromial_clearance_mm"], mid["subacromial_clearance_mm"])

    def test_reduced_upward_rotation_causes_impingement(self) -> None:
        result = sim.simulate_shoulder_motion("flexion", upward_rotation_scale=0.2)
        self.assertTrue(result["impingement_detected"])
        self.assertGreater(result["impingement_sample_count"], 0)
        flagged = [row for row in result["samples"] if row["humeral_head_impingement"]]
        self.assertTrue(all(row["subacromial_clearance_mm"] < 6.0 for row in flagged))
        self.assertTrue(all(row["elevation_deg"] > 20.0 for row in flagged))

    def test_threshold_controls_flag(self) -> None:
        loose = sim.simulate_shoulder_motion("flexion", impingement_threshold_mm=8.0)
        self.assertTrue(loose["impingement_detected"])
        strict = sim.simulate_shoulder_motion("flexion", impingement_threshold_mm=1.0)
        self.assertFalse(strict["impingement_detected"])

    def test_clearance_never_below_floor(self) -> None:
        result = sim.simulate_shoulder_motion("flexion", upward_rotation_scale=0.0, impingement_threshold_mm=50.0)
        self.assertTrue(all(
            row["subacromial_clearance_mm"] >= sim.MIN_SUBACROMIAL_CLEARANCE_MM for row in result["samples"]
        ))


class CrossSectionTests(unittest.TestCase):
    def test_six_upper_arm_muscles_are_profiled(self) -> None:
        self.assertEqual(len(sim.CROSS_SECTION_MUSCLES), 6)
        row = sim.simulate_shoulder_motion()["samples"][0]
        for muscle in sim.CROSS_SECTION_MUSCLES:
            self.assertIn("csa_" + muscle + "_cm2", row)
            self.assertGreater(row["csa_" + muscle + "_cm2"], 0.0)
        self.assertEqual(row["cross_section_depth_cm"], 18.4)

    def test_reference_csa_matches_app_values(self) -> None:
        self.assertEqual(sim.REFERENCE_CSA_CM2["biceps_long_head"], 1.1)
        self.assertEqual(sim.REFERENCE_CSA_CM2["biceps_short_head"], 1.8)
        self.assertEqual(sim.REFERENCE_CSA_CM2["coracobrachialis"], 0.2)
        self.assertEqual(sim.REFERENCE_CSA_CM2["triceps_long_head"], 1.6)
        self.assertEqual(sim.REFERENCE_CSA_CM2["triceps_lateral_head"], 1.5)
        self.assertEqual(sim.REFERENCE_CSA_CM2["triceps_medial_head"], 2.2)

    def test_csa_is_nonnegative_and_total_is_sum(self) -> None:
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset)["samples"]:
                values = [row["csa_" + m + "_cm2"] for m in sim.CROSS_SECTION_MUSCLES]
                self.assertTrue(all(v >= 0.0 for v in values))
                self.assertAlmostEqual(sum(values), row["upper_arm_csa_total_cm2"], places=12)

    def test_overhead_elevation_moves_arm_out_of_fixed_slice(self) -> None:
        self.assertEqual(sim.arm_in_slice_fraction(0.0), 1.0)
        self.assertEqual(sim.arm_in_slice_fraction(170.0), 0.0)
        fractions = [sim.arm_in_slice_fraction(e) for e in range(181)[::5]]
        self.assertTrue(all(b <= a for a, b in itertools.pairwise(fractions)))
        result = sim.simulate_shoulder_motion("flexion")
        peak = result["samples"][result["peak_index"]]
        self.assertEqual(peak["upper_arm_csa_total_cm2"], 0.0)

    def test_activation_bulges_csa_slightly(self) -> None:
        relaxed = sim.cross_section_csa(10.0, 0.0)
        active = sim.cross_section_csa(10.0, 1.0)
        for muscle in sim.CROSS_SECTION_MUSCLES:
            self.assertAlmostEqual(active[muscle], relaxed[muscle] * 1.10, places=12)


class XrayTests(unittest.TestCase):
    def test_beer_lambert_transmission_decreases_with_attenuation(self) -> None:
        values = [sim.beer_lambert_transmission(a / 10.0) for a in range(120)]
        self.assertEqual(values[0], 1.0)
        self.assertTrue(all(b < a for a, b in itertools.pairwise(values)))
        self.assertTrue(all(0.0 < v <= 1.0 for v in values))

    def test_views_obey_beer_lambert(self) -> None:
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset)["samples"]:
                for view in sim.XRAY_VIEWS:
                    prefix = "xray_" + view + "_"
                    attenuation = row[prefix + "attenuation"]
                    expected = (
                        sim.MU_SOFT_TISSUE_PER_CM * row[prefix + "soft_tissue_path_cm"]
                        + sim.MU_BONE_PER_CM * row[prefix + "bone_path_cm"]
                    )
                    with self.subTest(preset=preset, view=view, step=row["step"]):
                        self.assertAlmostEqual(attenuation, expected, places=12)
                        self.assertAlmostEqual(row[prefix + "transmission"], math.exp(-attenuation), places=15)
                        self.assertAlmostEqual(
                            row[prefix + "optical_density"], attenuation / math.log(10.0), places=12
                        )
                        self.assertAlmostEqual(
                            row[prefix + "path_length_cm"],
                            row[prefix + "soft_tissue_path_cm"] + row[prefix + "bone_path_cm"],
                            places=12,
                        )

    def test_transmission_is_monotone_in_path_length_across_views(self) -> None:
        points = []
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset, sample_count=13)["samples"]:
                for view in sim.XRAY_VIEWS:
                    prefix = "xray_" + view + "_"
                    points.append((row[prefix + "attenuation"], row[prefix + "transmission"]))
        points.sort()
        transmissions = [t for _, t in points]
        self.assertTrue(all(b <= a for a, b in itertools.pairwise(transmissions)))

    def test_lateral_view_is_more_attenuated_than_ap(self) -> None:
        row = sim.simulate_shoulder_motion()["samples"][0]
        self.assertLess(row["xray_true_lateral_transmission"], row["xray_true_ap_transmission"])

    def test_unknown_view_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            sim.xray_view("axial", 10.0, 10.0)
        with self.assertRaises(ValueError):
            sim.beer_lambert_transmission(-0.1)


class EmgTests(unittest.TestCase):
    def test_activation_stays_within_percent_bounds(self) -> None:
        for preset in sim.PRESET_ORDER:
            for row in sim.simulate_shoulder_motion(preset)["samples"]:
                for muscle in sim.EMG_MUSCLES:
                    value = row["emg_" + muscle + "_percent"]
                    self.assertGreaterEqual(value, 0.0)
                    self.assertLessEqual(value, 100.0)
                self.assertGreaterEqual(row["emg_mean_percent"], 0.0)
                self.assertLessEqual(row["emg_mean_percent"], 100.0)

    def test_ten_muscles_are_reported(self) -> None:
        self.assertEqual(len(sim.EMG_MUSCLES), 10)
        for name in (
            "serratus_anterior_upper", "serratus_anterior_lower", "teres_minor", "teres_major",
            "trapezius_upper", "trapezius_middle", "trapezius_lower", "deltoid_anterior",
            "latissimus_dorsi", "pectoralis_major",
        ):
            self.assertIn(name, sim.EMG_MUSCLES)

    def test_peaks_match_preset_table_and_rest_is_baseline(self) -> None:
        for preset in sim.PRESET_ORDER:
            result = sim.simulate_shoulder_motion(preset)
            rest = result["samples"][0]
            for muscle in sim.EMG_MUSCLES:
                with self.subTest(preset=preset, muscle=muscle):
                    self.assertAlmostEqual(result["emg_peak_percent"][muscle], sim.EMG_PEAK_PERCENT[preset][muscle])
                    self.assertAlmostEqual(rest["emg_" + muscle + "_percent"], sim.EMG_BASELINE_PERCENT)

    def test_flexion_agonist_is_anterior_deltoid_and_rotation_agonist_is_teres_minor(self) -> None:
        flexion = sim.simulate_shoulder_motion("flexion")["emg_peak_percent"]
        self.assertEqual(max(flexion, key=flexion.get), "deltoid_anterior")
        rotation = sim.simulate_shoulder_motion("external_rotation_1st")["emg_peak_percent"]
        self.assertEqual(max(rotation, key=rotation.get), "teres_minor")

    def test_activation_rises_with_phase(self) -> None:
        previous = -1.0
        for i in range(11):
            value = sim.emg_activation("flexion", i / 10.0)["deltoid_anterior"]
            self.assertGreater(value, previous)
            previous = value


class DeterminismAndValidationTests(unittest.TestCase):
    def test_runs_are_deterministic(self) -> None:
        for preset in sim.PRESET_ORDER:
            self.assertEqual(sim.simulate_shoulder_motion(preset), sim.simulate_shoulder_motion(preset))
        self.assertEqual(sim.simulate_shoulder_motion_presets(), sim.simulate_shoulder_motion_presets())

    def test_all_presets_summary(self) -> None:
        result = sim.simulate_shoulder_motion_presets(sample_count=15)
        self.assertEqual([row["preset"] for row in result["summary"]], list(sim.PRESET_ORDER))
        self.assertFalse(result["animation_played"])

    def test_invalid_numeric_inputs_are_rejected(self) -> None:
        cases = (
            {"duration_s": 0.0},
            {"duration_s": -1.0},
            {"duration_s": math.nan},
            {"duration_s": math.inf},
            {"duration_s": True},
            {"duration_s": "6.2"},
            {"sample_count": 1},
            {"sample_count": 0},
            {"sample_count": -3},
            {"sample_count": 2.5},
            {"sample_count": True},
            {"upward_rotation_scale": -0.1},
            {"upward_rotation_scale": math.nan},
            {"impingement_threshold_mm": 0.0},
            {"impingement_threshold_mm": -2.0},
        )
        for kwargs in cases:
            with self.subTest(**{k: repr(v) for k, v in kwargs.items()}), self.assertRaises(ValueError):
                sim.simulate_shoulder_motion("flexion", **kwargs)  # type: ignore[arg-type]

    def test_phase_and_time_bounds(self) -> None:
        for phase in (-0.1, 1.1, math.nan):
            with self.subTest(phase=phase), self.assertRaises(ValueError):
                sim.shoulder_state("flexion", phase)
        for t in (-0.1, 6.3):
            with self.subTest(t=t), self.assertRaises(ValueError):
                sim.motion_phase(t)
        with self.assertRaises(ValueError):
            sim.motion_phase(1.0, 0.0)

    def test_samples_do_not_contain_nested_walks(self) -> None:
        for row in sim.simulate_shoulder_motion()["samples"]:
            for value in row.values():
                self.assertNotIsInstance(value, (list, dict))


class GuideTests(unittest.TestCase):
    def test_guide_covers_four_modes_and_five_presets(self) -> None:
        summary = guide.guide_summary()
        self.assertEqual([m["mode"] for m in summary["app_modes"]], list(guide.APP_MODES))
        self.assertEqual(len(guide.APP_MODES), 4)
        self.assertEqual(list(summary["presets"]), list(sim.PRESET_ORDER))
        for preset in sim.PRESET_ORDER:
            self.assertEqual(list(summary["presets"][preset]["modes"]), list(guide.APP_MODES))
        self.assertFalse(summary["animation_played"])
        self.assertTrue(summary["source"].endswith("/2136456780381372462"))

    def test_kinematics_mode_reports_peak_flexion(self) -> None:
        view = guide.kinematics_rhythm_view("flexion")
        self.assertAlmostEqual(view["peak"]["flexion_deg"], 170.0, places=6)
        self.assertAlmostEqual(view["peak_rhythm_ratio"], 2.741935, places=6)
        self.assertFalse(view["impingement_detected"])
        self.assertTrue(view["returned_to_rest"])

    def test_cross_section_mode_lists_six_muscles(self) -> None:
        view = guide.cross_section_view("flexion")
        self.assertEqual(list(view["rest"]["muscles_cm2"]), list(sim.CROSS_SECTION_MUSCLES))
        self.assertEqual(view["slice_depth_below_joint_cm"], 18.4)

    def test_xray_mode_lists_three_views(self) -> None:
        view = guide.xray_view_summary("abduction")
        self.assertEqual([v["view"] for v in view["views"]], list(sim.XRAY_VIEWS))
        for item in view["views"]:
            self.assertLessEqual(item["min_transmission"], item["max_transmission"])

    def test_emg_mode_ranks_agonists(self) -> None:
        table = guide.emg_peak_table("flexion")
        self.assertEqual(len(table["table"]), 10)
        self.assertEqual(table["top_agonist"], "deltoid_anterior")
        self.assertEqual(guide.emg_peak_table("external_rotation_1st")["top_agonist"], "teres_minor")

    def test_guide_rejects_mismatched_result(self) -> None:
        run = sim.simulate_shoulder_motion("abduction")
        with self.assertRaises(ValueError):
            guide.preset_guide("flexion", run)
        with self.assertRaises(ValueError):
            guide.guide_summary(run)

    def test_guide_accepts_preset_collection(self) -> None:
        data = sim.simulate_shoulder_motion_presets(sample_count=11)
        self.assertEqual(guide.preset_guide("pnf_d2", data)["preset"], "pnf_d2")
        self.assertEqual(guide.guide_summary(data)["summary"], data["summary"])


if __name__ == "__main__":
    unittest.main()
