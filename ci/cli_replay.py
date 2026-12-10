"""Produce the same CLI evidence on each Python tested by the shared CI action."""

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "fluidfullspeedsimulation.py"

if __name__ == "__main__" and not __package__:
    sys.path.insert(0, str(ROOT))
from fluidlib import load_cli_args


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for TTL and JSONL output")
    output = parser.parse_args(argv).output
    output.mkdir()

    cli_args = load_cli_args()
    command = cli_args.Command((sys.executable, "-B", "-S", str(CLI)))
    ttl = output / "experiments.ttl"
    with ttl.open("wb") as stream:
        cli_args.run_command(command.positional("ttl", "experiments"),
                             capture=False, stdout_file=stream, check=True)

    paths = [ttl]
    for experiment, name, options in (("E01", "integrator", []), ("E11", "moniac", ["--ttl", ttl]), ("E34", "daniell", [])):
        summary = output / f"{name}.json"
        traces = output / f"{name}.jsonl"
        with summary.open("wb") as stream:
            cli_args.run_command(command.positional("run", experiment, *options, "--json", "--jsonl", traces),
                                 capture=False, stdout_file=stream, check=True)
        paths.extend((summary, traces))

    for path in paths:
        if not path.stat().st_size:
            parser.exit(1, f"empty CLI output: {path.name}\n")


if __name__ == "__main__":
    main()
