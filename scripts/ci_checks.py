"""CI helper commands for FluidFullSpeedSimulation declarative workflows."""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _run(cmd: list[str], *, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=check)


def select_pytest_targets(run_all: str, selected_suites: str) -> list[str]:
    if run_all != "false":
        return ["tests"]
    try:
        suites = json.loads(selected_suites)
    except ValueError:
        return ["tests"]
    if not isinstance(suites, list) or not suites:
        return ["tests"]
    if not all(isinstance(name, str) and re.fullmatch(r"test_[a-z_]+", name) for name in suites):
        return ["tests"]
    paths = [ROOT / "tests" / f"{name}.py" for name in suites]
    if not all(path.is_file() for path in paths):
        return ["tests"]
    return [path.relative_to(ROOT).as_posix() for path in paths]


def cmd_run_tests(*, run_all: str, selected_suites: str, junitxml: Path) -> int:
    targets = select_pytest_targets(run_all, selected_suites)
    if targets == ["tests"]:
        _run(["uv", "run", "--locked", "python", "fluidfullspeedsimulation.py", "demos", "--check"], cwd=ROOT)
    (ROOT / junitxml).parent.mkdir(parents=True, exist_ok=True)
    result = _run([
        "uv", "run", "--locked", "python", "-m", "pytest", "-q", *targets, f"--junitxml={junitxml}",
    ], cwd=ROOT, check=False)
    return result.returncode


def cmd_runtime_compat(*, runner_os: str) -> int:
    if runner_os != "Linux":
        _run([sys.executable, "-S", "-m", "unittest", "discover", "-s", "tests", "-v"], cwd=ROOT)
    _run([sys.executable, "-S", "fluidfullspeedsimulation.py", "run", "E01"], cwd=ROOT)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    rt = sub.add_parser("run-tests", help="Run affected or full pytest suite with JUnit output.")
    rt.add_argument("--run-all", default=os.environ.get("RUN_ALL", "true"), help="Change-detection run_all flag.")
    rt.add_argument("--selected-suites", default=os.environ.get("SELECTED_SUITES", "[]"), help="Selected suites JSON.")
    rt.add_argument("--junitxml", type=Path, default=Path("build/test-results/pytest-3.15.xml"), help="JUnit XML path.")

    rc = sub.add_parser("runtime-compat", help="Run stdlib runtime compatibility checks for the current OS.")
    rc.add_argument("--runner-os", default=os.environ.get("RUNNER_OS", ""), help="GitHub Actions RUNNER_OS.")

    args = parser.parse_args(argv)
    if args.command == "run-tests":
        return cmd_run_tests(run_all=args.run_all, selected_suites=args.selected_suites, junitxml=args.junitxml)
    if args.command == "runtime-compat":
        return cmd_runtime_compat(runner_os=args.runner_os)
    raise SystemExit(2)


if __name__ == "__main__":
    raise SystemExit(main())
