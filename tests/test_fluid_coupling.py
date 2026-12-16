import json
import tempfile
import unittest
from pathlib import Path

import fluidfullspeedsimulation as ffs

from fluidlib.fluid_coupling import MODES, simulate_fluid_coupling


class FluidCouplingTests(unittest.TestCase):
    def test_every_mode_conserves_momentum_packets(self):
        for mode in MODES:
            res = simulate_fluid_coupling(mode, steps=15)
            self.assertTrue(res["conserved"], mode)
            for row in res["history"]:
                self.assertEqual(
                    row["drive"] + row["chamber"] + row["turbine"] + row["load"], 100)

    def test_empty_blocks_while_locked_outruns_filled_and_magnetic(self):
        empty = simulate_fluid_coupling("empty")
        filled = simulate_fluid_coupling("filled")
        locked = simulate_fluid_coupling("locked")
        magnetic = simulate_fluid_coupling("magnetic")

        self.assertEqual(empty["load"], 0)
        self.assertEqual(empty["history"][-1]["drive"], 100)
        self.assertGreater(locked["load"], filled["load"])
        self.assertGreater(filled["load"], magnetic["load"])
        self.assertGreater(magnetic["load"], 0)
        self.assertGreater(locked["history"][4]["load"], filled["history"][4]["load"])
        self.assertTrue(any(row["chamber"] > 0 for row in filled["history"]))
        self.assertTrue(all(row["chamber"] == 0 for row in magnetic["history"]))
        self.assertTrue(all(row["chamber"] == 0 for row in locked["history"]))

    def test_default_loads_and_integer_history(self):
        expected = {"empty": 0, "locked": 80, "magnetic": 20, "filled": 40}
        for mode, load in expected.items():
            with self.subTest(mode=mode):
                result = simulate_fluid_coupling(mode)
                self.assertEqual(result["load"], load)
                cumulative = 0
                for row in result["history"]:
                    cumulative += row["step_load"]
                    self.assertEqual(row["load"], cumulative)
                    self.assertEqual(row["slip"] + row["load"], 100)
                    self.assertTrue(all(type(v) is int for v in row.values()))
                    self.assertTrue(all(v >= 0 for v in row.values()))

    def test_filled_chamber_capacity_and_rates(self):
        tight = simulate_fluid_coupling(
            "filled", steps=5, initial_drive=20, chamber_capacity=2,
            pump_rate=5, turbine_rate=1, load_rate=1)
        self.assertLessEqual(max(row["chamber"] for row in tight["history"]), 2)
        self.assertEqual(tight["history"][0]["step_pump"], 2)
        self.assertEqual(tight["load"], 5)

        drained = simulate_fluid_coupling(
            "filled", steps=30, initial_drive=10, chamber_capacity=10,
            pump_rate=10, turbine_rate=10, load_rate=10)
        self.assertEqual(drained["load"], 10)
        self.assertEqual(drained["slip"], 0)

    def test_include_initial_and_zero_drive(self):
        with_initial = simulate_fluid_coupling("filled", include_initial=True)
        without = simulate_fluid_coupling("filled")
        self.assertEqual(with_initial["history"][0]["step"], 0)
        self.assertEqual(with_initial["history"][0]["load"], 0)
        self.assertEqual(with_initial["history"][1:], without["history"])
        zero = simulate_fluid_coupling("locked", initial_drive=0)
        self.assertEqual(zero["load"], 0)
        self.assertTrue(zero["conserved"])

    def test_registered_experiment_and_jsonl_preserve_actual_history(self):
        report = ffs.run_experiment("fluid-coupling")
        self.assertEqual(report["id"], "E36")
        self.assertTrue(report["ok"], report["checks"])
        self.assertEqual(ffs.resolve("🛢️"), "E36")
        for bad in ("1", None, True, -1, 0.5):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "initial_drive"):
                ffs.run_experiment("E36", initial_drive=bad)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.jsonl"
            self.assertEqual(ffs.main(["run", "E36", "--jsonl", str(path)]), 0)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 80)
        for mode, expected in (("empty", 0), ("locked", 80), ("magnetic", 20), ("filled", 40)):
            observed = [row for row in rows if row["run"] == mode]
            actual = simulate_fluid_coupling(mode)["history"]
            self.assertEqual(observed, [
                {"id": "E36", "slug": "fluid-coupling", "run": mode, **row} for row in actual])
            self.assertEqual(observed[-1]["load"], expected)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_fluid_coupling("unknown")
        with self.assertRaises(ValueError):
            simulate_fluid_coupling("filled", steps=0)
        with self.assertRaises(ValueError):
            simulate_fluid_coupling("filled", chamber_capacity=0)
        with self.assertRaises(ValueError):
            simulate_fluid_coupling("empty", include_initial=1)
        for key in ("steps", "initial_drive", "chamber_capacity", "pump_rate",
                    "turbine_rate", "load_rate", "soft_rate"):
            for bad in (-1, 0.5, 1.0, True, False, None, "2", float("nan"), float("inf")):
                if key == "steps" and bad == True:
                    continue  # bool subclasses int; steps=True would be 1
                with self.subTest(key=key, bad=bad), self.assertRaisesRegex(ValueError, key):
                    simulate_fluid_coupling("filled", **{key: bad})


if __name__ == "__main__":
    unittest.main()
