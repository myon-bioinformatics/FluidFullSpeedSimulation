"""Acceptance and still-projection checks for the two joint steps."""
import json
import shutil
import subprocess
import sys
import tempfile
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

    def test_joint_step_resolves_vendor_from_checkout_not_process_directory(self) -> None:
        root = Path(__file__).resolve().parents[1]
        script = """
import json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from fluidlib.joint_step_sim import simulate_joint_step
result = simulate_joint_step()
print(json.dumps({"result": result, "origin": str(Path(sys.modules["ssis_saka_metrics"].__file__).resolve())}, sort_keys=True))
"""
        def run(checkout, cwd, code=script):
            return subprocess.run([sys.executable, "-S", "-B", "-c", code, str(checkout)],
                                  cwd=cwd, capture_output=True, text=True, check=False, timeout=120)

        baseline = run(root, root)
        self.assertEqual(baseline.returncode, 0, baseline.stderr)
        expected = json.loads(baseline.stdout)
        self.assertEqual(expected["origin"], str(root / "vendor/saka_metrics.py"))
        with tempfile.TemporaryDirectory() as folder:
            outside = Path(folder) / "outside"
            outside.mkdir()
            fresh = run(root, outside)
            self.assertEqual(fresh.returncode, 0, fresh.stderr)
            self.assertEqual(json.loads(fresh.stdout), expected)
            # A same-named CWD file must never substitute for the fixed vendor.
            (outside / "vendor").mkdir()
            decoy = outside / "vendor/saka_metrics.py"
            decoy.write_text('raise RuntimeError("wrong CWD vendor")\n', encoding="utf-8")
            contaminated = run(root, outside)
            self.assertEqual(contaminated.returncode, 0, contaminated.stderr)
            self.assertEqual(json.loads(contaminated.stdout), expected)
            # Existing source-identity checks still reject a pre-bound wrong module.
            invalid = script.replace("result = simulate_joint_step()", """
import types
wrong = types.ModuleType("ssis_saka_metrics")
wrong.__file__ = str(Path.cwd() / "vendor/saka_metrics.py")
sys.modules[wrong.__name__] = wrong
result = simulate_joint_step()
""")
            collision = run(root, outside, invalid)
            self.assertNotEqual(collision.returncode, 0)
            self.assertIn("module name already bound to another source: ssis_saka_metrics", collision.stderr)
            # Missing checked-out vendor fails closed even if the decoy is available.
            isolated = Path(folder) / "isolated"
            shutil.copytree(root / "fluidlib", isolated / "fluidlib", ignore=shutil.ignore_patterns("__pycache__"))
            shutil.copytree(root / "vendor", isolated / "vendor", ignore=shutil.ignore_patterns("saka_metrics.py", "__pycache__"))
            missing_script = script.replace("result = simulate_joint_step()", """
try:
    result = simulate_joint_step()
except FileNotFoundError as error:
    print(json.dumps({"missing": str(Path(error.filename).resolve())}))
    sys.exit(2)
""")
            missing = run(isolated, outside, missing_script)
            self.assertEqual(missing.returncode, 2, missing.stderr)
            self.assertEqual(json.loads(missing.stdout)["missing"], str((isolated / "vendor/saka_metrics.py").resolve()))
            self.assertNotIn("wrong CWD vendor", missing.stderr)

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
