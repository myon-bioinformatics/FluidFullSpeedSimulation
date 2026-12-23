#!/usr/bin/env python3
"""Run selected or full FluidFullSpeedSimulation pytest targets with demos check via cli_args."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))
from fluidlib import load_cli_args


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--junitxml", default="build/test-results/pytest-3.15.xml",
                        help="path for pytest JUnit XML output")
    parser.add_argument("--run-all", default=os.environ.get("RUN_ALL", "true"),
                        help="classify-changes run_all output ('false' enables subset selection)")
    parser.add_argument("--selected-suites", default=os.environ.get("SELECTED_SUITES", "[]"),
                        help="classify-changes selected_suites JSON array")
    args = parser.parse_args(argv)
    cli_args = load_cli_args()
    targets = cli_args.suite_paths(ROOT, args.run_all, args.selected_suites) or ["tests"]
    version = f"{sys.version_info.major}.{sys.version_info.minor}"
    if targets == ["tests"]:
        demo = cli_args.run_command(
            cli_args.uv_python_command(version, "ffss.py", "demos", "--check", locked=True),
            cwd=ROOT,
            capture=False,
        )
        if demo.returncode != 0:
            return 1 if demo.returncode is None else demo.returncode
    junit_path = ROOT / args.junitxml
    junit_path.parent.mkdir(parents=True, exist_ok=True)
    # 🧵 pytest-xdist: whole files per worker (class fixtures such as test_experiments' run-all stay shared).
    result = cli_args.run_command(
        cli_args.uv_python_command(version, "-m", "pytest", "-q", "-n", "auto", "--dist", "loadfile", "--durations=25", *targets,
                                   f"--junitxml={args.junitxml}", locked=True),
        cwd=ROOT,
        capture=False,
    )
    return 1 if result.returncode is None else result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
