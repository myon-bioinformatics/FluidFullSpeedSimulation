"""🔒 共通の検査（親の vendor/fleet_check.py）: vendor.lock.json と vendor/ のバイト列、親 workflow の固定 commit。"""

import importlib.util
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile


def load_vendored(name, relpath):
    """Load a vendored file by path under a repo-unique name (cli_args README: Loading a vendored copy)."""
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / relpath)
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


fleet = load_vendored("fluidfullspeedsimulation_fleet_check", "vendor/fleet_check.py")

ROOT = fleet.repo_root(__file__)
PARENT_PINS = {"main"}
ACCEPTED = {
    "vendor/cli_args.py",
    "vendor/py_launch.cjs",
    "vendor/fleet_check.py",
}  # 🔁 locked destinations; they follow main


class Fleet(unittest.TestCase):
    def test_vendored_files_match_the_lock(self):
        rows = fleet.check_lock(ROOT)
        self.assertEqual({w for w in rows if not w.endswith("-LICENSE")}, set(ACCEPTED))

    def test_parent_workflows_use_the_reviewed_commit(self):
        self.assertEqual(set(fleet.parent_refs(ROOT)), PARENT_PINS)




class SharedFailureHandoffTests(unittest.TestCase):
    def test_all_ci_prerequisites_reach_parent_collector(self):
        with self.subTest(collector="failure-identity"):
            collector = fleet.workflow_job(ROOT, "failure-identity", "ci.yml")
            self.assertIn("needs: [changes, test, python-result-parity, runtime, actionlint, follow-main]", collector)
            self.assertIn("if: ${{ !cancelled() && (needs.changes.result != 'success' || needs.changes.outputs.product_changed != 'false' || contains(needs.*.result, 'failure')) }}", collector)
            self.assertIn("producer-failed: ${{ contains(needs.*.result, 'failure') }}", collector)
            self.assertIn("reusable-junit-identity.yml@main", collector)
            self.assertIn("contents: read", collector)
            self.assertIn("actions: read", collector)
            self.assertNotIn(": write", collector)


if __name__ == "__main__":
    unittest.main()


# 🧰 Scripts: 📝 each one describes itself and ⌨️ one that reads sys.argv declares its arguments (argparse /
# cli_args). Read with ast, never run; the portfolio's script catalog reads the same facts.

class ScriptsDescribeThemselves(unittest.TestCase):
    def test_every_script_has_a_description_and_declared_arguments(self):
        fleet.check_scripts(fleet.repo_root(__file__))

    def test_pull_request_ci_stays_quick(self):
        # ⏱ push limited to branches, superseded PR runs cancelled, every job timed (fleet_check.check_ci)
        fleet.check_ci(fleet.repo_root(__file__))

    def test_root_scripts_import_only_the_standard_library(self):
        root = fleet.repo_root(__file__)
        for path in sorted(root.glob("*.py")):
            if path.name != "conftest.py":
                fleet.check_imports(root, path.name)

    def test_no_top_level_vendor_package_imports(self):
        assert fleet.check_no_vendor_package_imports(ROOT) == []


class ConsolidatedRuntimeTests(unittest.TestCase):
    def test_runtime_contract_and_schedule_live_in_primary_ci(self):
        self.assertFalse((ROOT / ".github/workflows/runtime-compatibility.yml").exists())
        ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "20 19 * * *"', ci)
        runtime = fleet.workflow_job(ROOT, "runtime", "ci.yml")
        self.assertIn("reusable-stdlib-runtime.yml@main", runtime)
        self.assertIn('python-versions: \'["3.12"]\'', runtime)
        self.assertIn('"os":"windows-latest","python":"3.15"', runtime)
        self.assertIn('"os":"macos-latest","python":"3.15"', runtime)
        self.assertIn("python -S -m unittest discover -s tests -v", runtime)
        self.assertIn("python -S fluidfullspeedsimulation.py run E01", runtime)
        test_job = fleet.workflow_job(ROOT, "test", "ci.yml")
        self.assertIn("python -S fluidfullspeedsimulation.py run E01", test_job)
        self.assertIn("python -S ci/run_tests.py --junitxml build/test-results/pytest-3.15.xml", test_job)
        self.assertNotIn("uv sync", test_job)
        self.assertIn('UV_PYTHON: "3.15"', test_job)
        lint = fleet.workflow_job(ROOT, "actionlint", "ci.yml")
        self.assertIn("reusable-actionlint.yml@main", lint)
        self.assertIn("enforce-rfp: true", lint)
        parity = fleet.workflow_job(ROOT, "python-result-parity", "ci.yml")
        self.assertIn('candidate-versions: "3.12"', parity)
        self.assertIn("compare-python-results@main", parity)
        follow = fleet.workflow_job(ROOT, "follow-main", "ci.yml")
        self.assertIn("github.event_name == 'schedule'", follow)
        self.assertIn("check: uv run --locked python -m pytest -q", follow)

    def test_ci_run_tests_selects_only_verified_suites(self):
        mod = load_vendored("fluidfullspeedsimulation_ci_run_tests", "ci/run_tests.py")
        self.assertEqual(mod.select_targets(ROOT, "true", '["test_cli"]'), ["tests"])
        self.assertEqual(mod.select_targets(ROOT, "false", '["test_cli"]'), ["tests/test_cli.py"])
        self.assertEqual(mod.select_targets(ROOT, "false", '["../bad"]'), ["tests"])
        self.assertEqual(mod.select_targets(ROOT, "false", '["test_missing"]'), ["tests"])
        self.assertEqual(mod.select_targets(ROOT, "false", "not-json"), ["tests"])

    def test_ci_runner_uses_managed_python_and_does_not_pass_unknown_exit(self):
        mod = load_vendored("fluidfullspeedsimulation_ci_run_tests", "ci/run_tests.py")
        cli = mod._load_cli_args()
        version = f"{sys.version_info.major}.{sys.version_info.minor}"
        with tempfile.TemporaryDirectory() as folder:
            report = str(Path(folder) / "report.xml")
            for returncode in (0, 7, None):
                with self.subTest(returncode=returncode), patch.object(
                        cli, "run_command",
                        return_value=cli.CommandResult(("uv",), returncode, "", "", True)
                ) as run:
                    result = mod.main(["--run-all", "false", "--selected-suites",
                                       '["test_cli"]', "--junitxml", report])
                    self.assertEqual(result, 1 if returncode is None else returncode)
                    run.assert_called_once()
                    self.assertEqual(run.call_args.args[0].argv, cli.uv_python_command(
                        version, "-m", "pytest", "-q", "tests/test_cli.py",
                        f"--junitxml={report}", locked=True).argv)
                    self.assertEqual(run.call_args.kwargs, {"cwd": ROOT, "capture": False})
            with patch.object(cli, "run_command", return_value=cli.CommandResult(
                    ("uv",), 4, "", "", True)) as run:
                self.assertEqual(mod.main(["--run-all", "true", "--junitxml", report]), 4)
                run.assert_called_once()
                self.assertEqual(run.call_args.args[0].argv, cli.uv_python_command(
                    version, "fluidfullspeedsimulation.py", "demos", "--check", locked=True).argv)
