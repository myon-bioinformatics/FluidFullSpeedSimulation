"""Produce the same CLI evidence on each Python tested by the shared CI action."""

import argparse
from pathlib import Path
import subprocess
import sys

CLI = Path(__file__).resolve().parents[1] / "fluidfullspeedsimulation.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for TTL and JSONL output")
    output = parser.parse_args().output
    output.mkdir()

    command = [sys.executable, "-B", "-S", str(CLI)]
    ttl = output / "experiments.ttl"
    with ttl.open("wb") as stream:
        subprocess.run([*command, "ttl", "experiments"], stdout=stream, check=True)

    paths = [ttl]
    for experiment, name, options in (("E01", "integrator", []), ("E11", "moniac", ["--ttl", ttl])):
        summary = output / f"{name}.json"
        traces = output / f"{name}.jsonl"
        with summary.open("wb") as stream:
            subprocess.run([*command, "run", experiment, *options, "--json", "--jsonl", traces],
                           stdout=stream, check=True)
        paths.extend((summary, traces))

    for path in paths:
        if not path.stat().st_size:
            parser.exit(1, f"empty CLI output: {path.name}\n")


if __name__ == "__main__":
    main()
