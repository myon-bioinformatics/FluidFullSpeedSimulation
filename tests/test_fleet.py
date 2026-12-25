"""🔒 共通の検査（親の vendor/fleet_check.py）: vendor.lock.json と vendor/ のバイト列、親 workflow の固定 commit。"""

import subprocess
import sys
from pathlib import Path
import unittest
from unittest.mock import patch
import tempfile


from fluidlib import load_cli_args


fleet = load_cli_args().load_vendored("fluidfullspeedsimulation_fleet_check", Path(__file__).resolve().parents[1] / "vendor/fleet_check.py")

ROOT = fleet.repo_root(__file__)
PARENT_PINS = {"main"}
ACCEPTED = {
    "fluidlib/simulation_inputs.py",
    "vendor/cli_args.py",
    "vendor/py_launch.cjs",
    "vendor/fleet_check.py",
    "AGENTS.md",  # 📜 the parent's canonical template
    "vendor/ssis_shallow_water_reference.py",
    "vendor/ssis_thermal_reference.py",
    "vendor/ssis_bernoulli_potential_flow_reference.py",
    "vendor/ssis_einstein_gr_reference.py",
    "vendor/ssis_maxwell_vacuum_reference.py",
    "vendor/ssis_symbolic_syntax_reference.py",
    "vendor/ssis_belt_launcher_reference.py",
    "vendor/ssis_swing_pump_reference.py",
    "vendor/ssis_archimedes_buoyancy_reference.py",
    "vendor/ssis_spring_launch_reference.py",
    "vendor/ssis_math_primitives.py",
    "vendor/ssis_collision_primitives.py",
    "vendor/ssis_taut_string_reference.py",
    "vendor/ssis_faraday_induction_reference.py",
    "vendor/ssis_tennis_racket_reference.py",
    "vendor/ssis_rigid_body_6dof_reference.py",
    "vendor/ssis_calculus.py",
    "vendor/ssis_fresnel_diffraction_reference.py",
    "vendor/ssis_poisson_ratio_reference.py",
    "vendor/ssis_afir_linear_bias_reference.py",
    "vendor/ssis_falling_chain_reference.py",
    "vendor/ssis_sphere_surface_element_reference.py",
    "vendor/ssis_illustrative_experiments_reference.py",
    "vendor/ssis_schrodinger_free_packet_reference.py",
    "vendor/ssis_golden_spiral_geometry_reference.py",
    "vendor/ssis_rigid_rotor_linear_drag_reference.py",
    "vendor/ssis_hydrogen_orbital_reference.py",
    "vendor/ssis_radiation_shield_reference.py",
    "vendor/ssis_heat_diffusion_1d_reference.py",
    "vendor/ssis_joint_step_reference.py",
    "vendor/saka_metrics.py",
    "vendor/ssis_flux_quantum_reference.py",
    "vendor/ssis_schwarzschild_ray_reference.py",
    "vendor/ssis_mechanism_train_reference.py",
    "vendor/ssis_radar_echo_reference.py",
    "vendor/ssis_cockcroft_walton_reference.py",
    "vendor/ssis_dielectric_breakdown_reference.py",
    "vendor/ssis_fiber_propagation_reference.py",
    "vendor/ssis_friction_reference.py",
    "vendor/ssis_stave_roof_reference.py",
    "vendor/ssis_resistivity_reference.py",
    "vendor/ssis_circuit_law_reference.py",
    "vendor/ssis_observatory_reference.py",
    "vendor/ssis_exam_science_common.py",
    "vendor/ssis_newton_gravitation_reference.py",
    "vendor/ssis_work_energy_reference.py",
    "vendor/ssis_orbital_speed_reference.py",
    "vendor/ssis_rocket_ascent_reference.py",
    "vendor/ssis_rocket_build_reference.py",
    "vendor/dragowing_gif.py",  # 🎞️ DRAgoWing encode_gif / read_gif for pixelwater GIFs
    "vendor/json_structure.py",  # 📜 Ironmate parse_toon for fluidlib/guide_tables.toon
    "vendor/toon_format/__init__.py",
    "vendor/toon_format/_api.py",
    "vendor/toon_format/_decoder.py",
    "vendor/toon_format/_encoder.py",
    "vendor/toon_format/_errors.py",
    "vendor/toon_format/_text.py",
    "vendor/toon_format/LICENSE",
    "vendor/ssis_klein_gordon_reference.py",
    "vendor/ssis_gorkov_acoustic_trap_reference.py",
    "vendor/ssis_pickup_bed_drag_reference.py",
    "vendor/ssis_lagrangian_disk_bowl_reference.py",
    "vendor/ssis_rutherford_scattering_reference.py",
    "vendor/ssis_geared_five_bar_reference.py",
    "vendor/ssis_tetris_piece_gravity_reference.py",
    "vendor/ssislib/signal.py",
    "vendor/ssislib/centroid.py",
    "vendor/observation_panels.py",
    "vendor/ssislib/LICENSE.signal-MIT",
    "formal/lean-toolchain",  # 🔁 the parent's shared Lean CI pins the toolchain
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
            self.assertIn("if: ${{ !cancelled() && ((needs.changes.result != 'success' || needs.changes.outputs.product_changed != 'false') && github.event.schedule != '20 0-18,20-23 * * *' || contains(needs.*.result, 'failure')) }}", collector)
            self.assertIn("producer-failed: ${{ contains(needs.*.result, 'failure') }}", collector)
            self.assertIn("reusable-junit-identity.yml@main", collector)
            self.assertIn("commit-sha: ${{ needs.test.outputs.tested-commit }}", collector)
            self.assertIn("artifact-id: ${{ needs.test.outputs.raw-artifact-id }}", collector)
            self.assertIn("require-artifact-id: true", collector)
            self.assertNotIn("artifact-pattern:", collector)
            self.assertNotIn("github.event.pull_request.head.sha", collector)
            self.assertNotIn("github.sha", collector)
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
        fleet.check_imports(fleet.repo_root(__file__), "*.py")

    def test_no_top_level_vendor_package_imports(self):
        assert fleet.check_no_vendor_package_imports(ROOT) == []


class ConsolidatedRuntimeTests(unittest.TestCase):
    def test_runtime_contract_and_schedule_live_in_primary_ci(self):
        ci = (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8")
        self.assertIn('cron: "20 19 * * *"', ci)
        runtime = fleet.workflow_job(ROOT, "runtime", "ci.yml")
        self.assertIn("reusable-stdlib-runtime.yml@main", runtime)
        self.assertIn('python-versions: \'["3.12"]\'', runtime)
        self.assertIn('"os":"windows-latest","python":"3.15"', runtime)
        self.assertIn('"os":"macos-latest","python":"3.15"', runtime)
        # 🗓 Daily full run only; pushes and PRs rely on pytest 3.15 and the 3.12 CLI comparison.
        self.assertIn("if: ${{ !cancelled() && github.event.schedule == '20 19 * * *' }}", runtime)
        self.assertIn("python -S -m unittest discover -s tests -p 'test_*.py' -v", runtime)
        self.assertIn("python -S ffss.py run E01", runtime)
        test_job = fleet.workflow_job(ROOT, "test", "ci.yml")
        self.assertIn("tested-commit: ${{ steps.source_checkout.outputs.commit }}", test_job)
        self.assertIn("raw-artifact-id: ${{ steps.raw_junit.outputs.artifact-id }}", test_job)
        upload = test_job.split("- name: Preserve raw JUnit", 1)[1]
        self.assertIn("id: raw_junit", upload)
        self.assertIn("if: always()", upload)
        self.assertIn("name: junit-py3.15", upload)
        self.assertIn("            build/test-results/pytest-3.15.xml\n", upload)
        # 🧾 The producer's own receipt travels in the same artifact, written before upload.
        self.assertIn("            build/test-results/producer-receipt.json\n", upload)
        receipt = test_job.split("- name: Record producer receipt", 1)[1].split("\n      - ", 1)[0]
        self.assertIn("PRODUCER_JOB_ID: ${{ job.check_run_id }}", receipt)
        self.assertIn("RECEIPT_DIR: build/test-results", receipt)
        self.assertIn("run: python -S shared-collector/scripts/ci_failure_handoff.py producer-receipt", receipt)
        self.assertIn("continue-on-error: true", receipt)
        self.assertLess(test_job.index("- name: Test with JUnit"), test_job.index("- name: Record producer receipt"))
        self.assertLess(test_job.index("- name: Record producer receipt"), test_job.index("- name: Preserve raw JUnit"))
        checkout = test_job.split("- uses: actions/checkout@", 1)[1].split("\n      - ", 1)[0]
        self.assertIn("id: source_checkout", checkout)
        self.assertIn("persist-credentials: false", checkout)
        self.assertIn("python -S ffss.py run E01", test_job)
        self.assertIn("python -S ci/run_tests.py --junitxml build/test-results/pytest-3.15.xml", test_job)
        # 🐺 Err-o-RoadRunner's sentinel wraps the suite and returns the runner's exit code; the propositions are declared
        # on the command. 🎭 NagoyAction gates that observation in the next step (PythDRagoras judges each condition).
        steps = test_job.split("\n      - ")
        suite = next(step for step in steps if step.startswith("name: Test with JUnit\n"))
        self.assertEqual(" ".join(suite.partition("run: >-\n")[2].split()), (
            "python -S build/sentinel-deps/erroroadrunner/erroroadrunner.py run --timeout 600 --summary"
            " --junit build/test-results/pytest-3.15.xml"
            " --report-json build/sentinel/sentinel.json --facts-json build/sentinel/sentinel-facts.json"
            ' --require "finishes=timed_out == false" --require "not_hung=hung == false"'
            ' --expect "keeps_talking=longest_silence_seconds < 300" --'
            " python -S ci/run_tests.py --junitxml build/test-results/pytest-3.15.xml"))
        self.assertNotIn("continue-on-error", suite)
        self.assertNotIn("\n        if:", suite)
        # 🤝 The parent's shared action holds the provider fetch, the role-report arguments and the artifact upload (its
        # own test pins them); this caller pins the action, the stage, its identity and the order around the suite.
        shared = "uses: myon-bioinformatics/myon-bioinformatics/.github/actions/sentinel@main\n"
        gate = steps[steps.index(suite) + 1]
        self.assertEqual(gate.split("\n      #", 1)[0].rstrip("\n"), (
            "name: Gate and preserve the suite observation\n"
            "        if: ${{ !cancelled() && hashFiles('build/sentinel/sentinel-facts.json') != '' }}\n"
            "        " + shared +
            "        with:\n"
            "          stage: gate\n"
            "          scope: ${{ github.run_id }}/attempt-${{ github.run_attempt }}/py3.15\n"
            # Not junit-*: the collector's expected report and the bound raw artifact stay as they are.
            "          artifact: sentinel-py3.15"))
        self.assertNotIn("build/sentinel", test_job.split("- name: Preserve raw JUnit", 1)[1])
        # The action's default path and observation (build/sentinel-deps, build/sentinel) are the ones the suite uses.
        fetched = steps[steps.index(suite) - 1]
        self.assertEqual(fetched.rstrip("\n"), (
            "name: Fetch the sentinel and its gate providers\n"
            "        " + shared +
            "        with:\n"
            "          stage: fetch"))
        self.assertEqual(test_job.count(shared), 2)
        self.assertNotIn("uv sync", test_job)
        self.assertIn('UV_PYTHON: "3.15"', test_job)
        # ♻️ Experiment results come back only outside the daily full run and are saved only from main, after a green suite.
        restore = test_job.split("- name: Restore reusable experiment results", 1)[1].split("\n      - ", 1)[0]
        self.assertIn("if: github.event_name != 'schedule'", restore)
        self.assertLess(test_job.index("- name: Restore reusable experiment results"), test_job.index("- name: Test with JUnit"))
        reuse = test_job.split("- name: Save reusable experiment results", 1)[1].split("\n      - ", 1)[0]
        self.assertIn("success() && github.event_name != 'pull_request'", reuse)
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
        runner = (ROOT / "ci/run_tests.py").read_text(encoding="utf-8")
        self.assertIn('cli_args.suite_paths(ROOT, args.run_all, args.selected_suites) or ["tests"]', runner)
        suite_paths = load_cli_args().suite_paths
        self.assertEqual(suite_paths(ROOT, "true", '["test_cli"]'), [])
        self.assertEqual(suite_paths(ROOT, "false", '["test_cli"]'), ["tests/test_cli.py"])
        for bad in ('["../bad"]', '["test_missing"]', "not-json"):
            self.assertEqual(suite_paths(ROOT, "false", bad), [])

    def test_ci_runner_uses_managed_python_and_does_not_pass_unknown_exit(self):
        mod = load_cli_args().load_vendored("fluidfullspeedsimulation_ci_run_tests", Path(__file__).resolve().parents[1] / "ci/run_tests.py")
        cli = load_cli_args()
        self.assertIs(mod.load_cli_args(), cli)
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
                        version, "-m", "pytest", "-q", "-n", "auto", "--dist", "loadfile", "tests/test_cli.py",
                        f"--junitxml={report}", locked=True).argv)
                    self.assertEqual(run.call_args.kwargs, {"cwd": ROOT, "capture": False})
            with patch.object(cli, "run_command", return_value=cli.CommandResult(
                    ("uv",), 4, "", "", True)) as run:
                self.assertEqual(mod.main(["--run-all", "true", "--junitxml", report]), 4)
                run.assert_called_once()
                self.assertEqual(run.call_args.args[0].argv, cli.uv_python_command(
                    version, "ffss.py", "demos", "--check", locked=True).argv)

    def test_cli_replay_stops_on_failed_child_and_preserves_partial_bytes(self):
        cli = load_cli_args()
        mod = cli.load_vendored("fluidfullspeedsimulation_ci_cli_replay", ROOT / "ci/cli_replay.py")
        self.assertIs(mod.load_cli_args(), cli)
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "failing_child.py"
            source.write_text("import sys\nsys.stdout.buffer.write(bytes([255, 10]))\nraise SystemExit(7)\n", encoding="utf-8")
            output = Path(folder) / "output"
            with patch.object(mod, "CLI", source), self.assertRaises(subprocess.CalledProcessError) as caught:
                mod.main([str(output)])
            self.assertEqual(caught.exception.returncode, 7)
            self.assertEqual((output / "experiments.ttl").read_bytes(), bytes([255, 10]))
            self.assertEqual([path.name for path in output.iterdir()], ["experiments.ttl"])
