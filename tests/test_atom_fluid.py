import json
import tempfile
import unittest
from pathlib import Path

import ffss as ffs

from fluidlib.atom_fluid import (
    SCENARIOS,
    SHELL_CAPS,
    atomic_model_lesson_records,
    atomic_model_lesson_steps,
    isotope_inventory_records,
    isotope_inventory_states,
    simulate_atom_fluid,
)


class AtomFluidTests(unittest.TestCase):
    def test_every_scenario_conserves_packets_and_ends_neutral(self):
        for scenario in SCENARIOS:
            res = simulate_atom_fluid(scenario, steps=15)
            self.assertTrue(res["conserved"], scenario)
            self.assertTrue(res["neutral"], scenario)
            for row in res["history"]:
                self.assertEqual(row["electrons"], row["free"] + row["K"] + row["L"] + row["M"])
                self.assertEqual(row["A"], row["Z"] + row["N"])
                self.assertTrue(all(type(row[shell]) is int and 0 <= row[shell] <= SHELL_CAPS[shell]
                                    for shell in SHELL_CAPS))

    def test_hydrogen_isotopes_share_electron_fall_but_differ_in_N(self):
        results = {name: simulate_atom_fluid(name) for name in ("protium", "deuterium", "tritium")}
        self.assertEqual([results[n]["N"] for n in ("protium", "deuterium", "tritium")], [0, 1, 2])
        free_series = [[row["free"] for row in results[n]["history"]] for n in results]
        self.assertEqual(free_series[0], free_series[1])
        self.assertEqual(free_series[1], free_series[2])
        self.assertEqual(free_series[0][0], 0)  # first recorded step already fell at rate 1
        for name, res in results.items():
            self.assertEqual(res["shells"], {"K": 1, "L": 0, "M": 0}, name)
            self.assertEqual(res["free"], 0, name)
            self.assertEqual(res["Z"], 1, name)

    def test_lithium_cascade_uses_m_as_delay_buffer(self):
        li = simulate_atom_fluid("lithium-excited", cascade_rate=1)
        self.assertEqual(li["shells"], {"K": 2, "L": 1, "M": 0})
        self.assertEqual(li["history"][0]["M"], 1)
        self.assertEqual(li["history"][0]["K"], 2)
        self.assertEqual(li["history"][1]["M"], 0)
        self.assertEqual(li["history"][1]["L"], 1)
        self.assertTrue(any(row["step_cascade"] > 0 for row in li["history"][:3]))
        slow = simulate_atom_fluid("lithium-excited", steps=5, cascade_rate=1)
        self.assertEqual(slow["history"][0]["step_cascade"], 2)

    def test_include_initial_and_weir_capacity(self):
        with_initial = simulate_atom_fluid("protium", include_initial=True)
        without = simulate_atom_fluid("protium")
        self.assertEqual(with_initial["history"][0]["step"], 0)
        self.assertEqual(with_initial["history"][0]["free"], 1)
        self.assertEqual(with_initial["history"][1:], without["history"])
        tight = simulate_atom_fluid("lithium-excited", steps=3, cascade_rate=8)
        for row in tight["history"]:
            for shell, cap in SHELL_CAPS.items():
                self.assertLessEqual(row[shell], cap)

    def test_still_isotope_and_lesson_records(self):
        states = isotope_inventory_states()
        self.assertEqual(states["²H"]["N"], 1)
        self.assertEqual(states["³H"]["A"], 3)
        inventory = isotope_inventory_records()
        self.assertEqual(len(inventory), 1)
        self.assertIn("frames", inventory[0])
        lesson = atomic_model_lesson_records()
        self.assertEqual(len(lesson), 1)
        self.assertEqual(len(atomic_model_lesson_steps()), 5)

    def test_registered_experiment_and_jsonl_preserve_actual_history(self):
        report = ffs.run_experiment("atom-fluid")
        self.assertEqual(report["id"], "E37")
        self.assertTrue(report["ok"], report["checks"])
        self.assertEqual(ffs.resolve("⚛️"), "E37")
        for bad in ("1", None, True, -1, 0.5):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "cascade_rate"):
                ffs.run_experiment("E37", cascade_rate=bad)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.jsonl"
            self.assertEqual(ffs.main(["run", "E37", "--jsonl", str(path)]), 0)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 80)
        for scenario in SCENARIOS:
            observed = [row for row in rows if row["run"] == scenario]
            actual = simulate_atom_fluid(scenario)["history"]
            self.assertEqual(observed, [
                {"id": "E37", "slug": "atom-fluid", "run": scenario, **row} for row in actual])

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_atom_fluid("unknown")
        with self.assertRaises(ValueError):
            simulate_atom_fluid("protium", steps=0)
        with self.assertRaises(ValueError):
            simulate_atom_fluid("protium", cascade_rate=0)
        with self.assertRaises(ValueError):
            simulate_atom_fluid("protium", include_initial=1)
        for key in ("steps", "cascade_rate"):
            for bad in (-1, 0.5, 1.0, False, None, "2", float("nan"), float("inf")):
                with self.subTest(key=key, bad=bad), self.assertRaisesRegex(ValueError, key):
                    simulate_atom_fluid("protium", **{key: bad})


if __name__ == "__main__":
    unittest.main()
