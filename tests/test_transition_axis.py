"""Observation walks keep a step axis, and a positive clock records 1/t."""

from __future__ import annotations

import importlib
import inspect
import pkgutil
import unittest

import fluidlib

from fluidlib.autocatalytic_reaction_sim import simulate_autocatalytic_reaction
from fluidlib.competitive_inhibition_sim import simulate_competitive_inhibition
from fluidlib.hill_kinetics_sim import simulate_hill_kinetics
from fluidlib.michaelis_menten_sim import simulate_michaelis_menten
from fluidlib.substrate_inhibition_sim import simulate_substrate_inhibition
from fluidlib.observation_axis import numbered_observations
from fluidlib.timeline import timeline_chart
from fluidlib.van_der_waals_sim import simulate_van_der_waals_compression


WALK_SUFFIXES = (
    "samples", "path", "history", "newton_path", "gd_path", "higgs_path", "bar_path",
)


def _walks(value, path=""):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _walks(item, f"{path}.{key}" if path else key)
    elif isinstance(value, list) and len(value) >= 2 and all(isinstance(row, dict) for row in value):
        yield path, value


class TransitionAxisTests(unittest.TestCase):
    def test_numbered_walk_records_step_and_rate(self) -> None:
        rows = numbered_observations([
            {"time_s": 0.0, "value": 1.0},
            {"time_s": 0.5, "value": 2.0},
            {"time_s": 0.5, "value": 3.0},
        ])
        self.assertEqual([row["step"] for row in rows], [0, 1, 2])
        self.assertIsNone(rows[0]["rate"])
        self.assertEqual(rows[1]["rate"], 2.0)
        self.assertIsNone(rows[2]["rate"])

    def test_explicit_rate_is_not_replaced_and_still_advances_clock(self) -> None:
        original = [
            {"time_s": 0.0, "rate": 0.0},
            {"time_s": 0.25, "rate": 0.4},
            {"time_s": 0.75},
            {"time_s": 1.0, "rate": None},
            {"time_s": 1.25},
            {"time_s": 1.25},
        ]
        snapshot = [dict(row) for row in original]
        rows = numbered_observations(original)
        self.assertEqual([row["step"] for row in rows], list(range(6)))
        self.assertEqual([row["rate"] for row in rows], [0.0, 0.4, 2.0, None, 4.0, None])
        self.assertEqual(original, snapshot)
        self.assertEqual(numbered_observations(rows), rows)

    def test_chemical_observation_rates_match_physical_laws(self) -> None:
        # The observation-axis helper must not replace an existing physical
        # rate with 1/delta_t (including the first or sole observation).
        for simulate, rate in (
            (simulate_michaelis_menten,
             lambda row: 0.5 * row["substrate"] / (0.2 + row["substrate"])),
            (simulate_hill_kinetics,
             lambda row: row["substrate"] ** 2 / (0.5 ** 2 + row["substrate"] ** 2)),
            (simulate_competitive_inhibition,
             lambda row: row["substrate"] / (0.2 * (1 + 0.5 / 0.25) + row["substrate"])),
            (simulate_autocatalytic_reaction,
             lambda row: 0.8 * row["a"] * row["b"]),
            (simulate_substrate_inhibition,
             lambda row: row["substrate"] / (0.2 + row["substrate"] + row["substrate"] ** 2 / 2.0)),
        ):
            for duration in (0.0, 2.0):
                for count in (0, 1, 7, 17):
                    with self.subTest(model=simulate.__name__, duration=duration, count=count):
                        result = simulate(duration_s=duration, steps=16, sample_count=count)
                        rows = result["samples"]
                        self.assertEqual(len(rows), count)
                        for index, row in enumerate(rows):
                            self.assertEqual(row["step"], index)
                            self.assertAlmostEqual(row["rate"], rate(row), places=14)
                        if rows and "rate" in result:
                            self.assertEqual(rows[-1]["rate"], result["rate"])

    def test_decreasing_volume_still_charts_on_step(self) -> None:
        result = simulate_van_der_waals_compression(sample_count=5)
        volumes = [row["molar_volume_m3_per_mol"] for row in result["samples"]]
        self.assertLess(volumes[-1], volumes[0])
        chart = timeline_chart(
            {"compression": result["samples"]},
            y="pressure_pa",
            label="圧力",
            unit="Pa",
        )
        self.assertEqual(chart["series"][0]["x"], [0, 1, 2, 3, 4])

    def test_default_simulation_walks_advance_on_step(self) -> None:
        checked = 0
        for module_info in pkgutil.iter_modules(fluidlib.__path__):
            if not module_info.name.endswith("_sim") or module_info.name == "centrality_spine_sim":
                continue
            module = importlib.import_module("fluidlib." + module_info.name)
            for name, function in inspect.getmembers(module, inspect.isfunction):
                if not name.startswith("simulate_") or function.__module__ != module.__name__:
                    continue
                signature = inspect.signature(function)
                if any(
                    parameter.default is parameter.empty
                    and parameter.kind not in (parameter.VAR_POSITIONAL, parameter.VAR_KEYWORD)
                    for parameter in signature.parameters.values()
                ):
                    continue
                kwargs = {"sample_count": 8} if "sample_count" in signature.parameters else {}
                result = function(**kwargs)
                if not isinstance(result, dict):
                    continue
                checked += 1
                for path, rows in _walks(result):
                    if not path.endswith(WALK_SUFFIXES):
                        continue
                    steps = [row.get("step") for row in rows]
                    stepped = (
                        all(isinstance(step, int) and not isinstance(step, bool) for step in steps)
                        and all(later > earlier for earlier, later in zip(steps, steps[1:]))
                    )
                    timed = False
                    for key in ("time_s", "t_s", "t", "time_h", "time_min"):
                        if key not in rows[0]:
                            continue
                        times = [row.get(key) for row in rows]
                        timed = all(isinstance(moment, (int, float)) and not isinstance(moment, bool) for moment in times) and all(
                            later > earlier for earlier, later in zip(times, times[1:])
                        )
                        break
                    self.assertTrue(stepped or timed, path)
                    if timed:
                        self.assertTrue(any(row.get("rate") for row in rows[1:]), path)
        self.assertGreaterEqual(checked, 130)


if __name__ == "__main__":
    unittest.main()
