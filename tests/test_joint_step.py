"""Acceptance and still-projection checks for the two joint steps."""
import unittest
from pathlib import Path

from fluidlib.joint_step_guide import LESSON_STEPS, joint_lesson_records, joint_state_frames
from fluidlib.joint_step_sim import simulate_joint_step
from fluidlib.ssis_fresnel_afir_bind import load_ssis_reference
from scripts.joint_step import DOC, observations, report


class JointStepSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_ssis_reference("joint_step")
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_joint_step_reference.py")
        self.assertEqual(round(ref.underdamped_peak_deg(), 1), 123.5)

    def test_discrete_step_matches_closed_form_and_order(self) -> None:
        res = simulate_joint_step()
        under = res["underdamped"]
        critical = res["critical"]
        self.assertLess(under["max_closed_form_error_deg"], 0.05)
        self.assertLess(critical["max_closed_form_error_deg"], 0.05)
        self.assertAlmostEqual(under["peak_deg"], 123.5, delta=0.2)
        self.assertTrue(res["underdamped_arrives_sooner"])
        self.assertTrue(res["underdamped_settles_later"])
        self.assertTrue(res["critical_has_no_overshoot"])
        self.assertFalse(res["animation_played"])

    def test_runs_from_another_working_directory(self) -> None:
        """🧭 vendor/saka_metrics.py はリポジトリの根から探す（外のフォルダから呼ばれても同じ結果）。"""
        import subprocess
        import sys
        import tempfile

        root = Path(__file__).resolve().parents[1]
        code = ("import sys; sys.path.insert(0, sys.argv[1]); "
                "from fluidlib.joint_step_sim import simulate_joint_step; "
                "print(round(simulate_joint_step()['underdamped']['peak_deg'], 1))")
        with tempfile.TemporaryDirectory() as elsewhere:
            done = subprocess.run([sys.executable, "-c", code, str(root)], cwd=elsewhere,
                                  capture_output=True, text=True, timeout=120)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "123.5"), done.stderr[-400:])

    def test_still_records_and_document(self) -> None:
        res = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(joint_lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(joint_state_frames(res)[0]), ["frames"])
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, res), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
