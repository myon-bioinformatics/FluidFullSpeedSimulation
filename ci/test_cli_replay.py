"""Compare the public verify outputs on the floor and reference interpreters."""
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import subprocess
import sys

CLI = Path(__file__).resolve().parents[1] / "fluidfullspeedsimulation.py"


def test_default_experiments_match_reference(tmp_path):
    def run(python, directory):
        directory.mkdir()
        with (directory / "summary.json").open("wb") as summary:
            subprocess.run(
                [python, "-S", str(CLI), "verify", "--json", "--jsonl", "runs.jsonl"],
                cwd=directory, stdout=summary, check=True,
            )
        with (directory / "experiments.ttl").open("wb") as turtle:
            subprocess.run(
                [python, "-S", str(CLI), "ttl", "experiments"],
                cwd=directory, stdout=turtle, check=True,
            )
        subprocess.run(
            [python, "-S", str(CLI), "run", "E11", "--ttl", "experiments.ttl", "--jsonl", "moniac.jsonl"],
            cwd=directory, stdout=subprocess.DEVNULL, check=True,
        )

    reference = tmp_path / "reference"
    candidate = tmp_path / "candidate"
    with ThreadPoolExecutor(max_workers=1) as pool:
        job = pool.submit(run, os.environ["FFSS_REFERENCE_PYTHON"], reference)
        run(sys.executable, candidate)
        job.result()

    for name in ("summary.json", "runs.jsonl", "experiments.ttl", "moniac.jsonl"):
        expected, actual = reference / name, candidate / name
        assert expected.stat().st_size > 0, name
        with expected.open("rb") as left, actual.open("rb") as right:
            expected_digest = hashlib.file_digest(left, "sha256").hexdigest()
            assert hashlib.file_digest(right, "sha256").hexdigest() == expected_digest, name
