#!/usr/bin/env python3
"""Run selected or full FluidFullSpeedSimulation pytest targets with demos check via cli_args."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITE_NAME = re.compile(r"^test_[a-z_]+$")


def _load_cli_args():
    name = "fluidfullspeedsimulation_ci_cli_args"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, ROOT / "vendor/cli_args.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
    return sys.modules[name]


def select_targets(root: Path, run_all: str, selected_suites: str) -> list[str]:
    """Resolve safe suite file paths from classify-changes outputs, or fall back to full tests/."""
    if run_all != "false":
        return ["tests"]
    try:
        parsed = json.loads(selected_suites)
    except ValueError:
        return ["tests"]
    if not isinstance(parsed, list) or not parsed:
        return ["tests"]
    targets = []
    for name in parsed:
        if not isinstance(name, str) or not SUITE_NAME.fullmatch(name):
            return ["tests"]
        rel = f"tests/{name}.py"
        if not (root / rel).is_file():
            return ["tests"]
        targets.append(rel)
    return targets


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junitxml", default="build/test-results/pytest-3.15.xml",
                        help="path for pytest JUnit XML output")
    parser.add_argument("--run-all", default=os.environ.get("RUN_ALL", "true"),
                        help="classify-changes run_all output ('false' enables subset selection)")
    parser.add_argument("--selected-suites", default=os.environ.get("SELECTED_SUITES", "[]"),
                        help="classify-changes selected_suites JSON array")
    args = parser.parse_args(argv)
    cli_args = _load_cli_args()
    targets = select_targets(ROOT, args.run_all, args.selected_suites)
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    if targets == ["tests"]:
        demo = cli_args.run_command(
            cli_args.uv_python_command(version, "fluidfullspeedsimulation.py", "demos", "--check", locked=True),
            cwd=ROOT,
            capture=False,
        )
        if demo.returncode != 0:
            return 1 if demo.returncode is None else demo.returncode
    junit_path = ROOT / args.junitxml
    junit_path.parent.mkdir(parents=True, exist_ok=True)
    result = cli_args.run_command(
        cli_args.uv_python_command(version, "-m", "pytest", "-q", *targets, f"--junitxml={args.junitxml}", locked=True),
        cwd=ROOT,
        capture=False,
    )
    return 1 if result.returncode is None else result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
