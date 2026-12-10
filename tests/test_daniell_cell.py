import json, tempfile, unittest
from pathlib import Path

import fluidfullspeedsimulation as ffs

from fluidlib.daniell_cell import simulate_daniell_cell


class DaniellCellTransportTests(unittest.TestCase):
    def test_all_regimes_conserve_atoms_and_ions_exactly(self):
        for kind in ("none", "impermeable", "porous"):
            res = simulate_daniell_cell(kind, steps=15)
            self.assertTrue(res["conserved"], kind)

    def test_porous_sustains_current_while_none_and_impermeable_stall(self):
        none_res = simulate_daniell_cell("none", steps=10)
        wall_res = simulate_daniell_cell("impermeable", steps=10)
        porous_res = simulate_daniell_cell("porous", steps=10)

        self.assertEqual(none_res["external_electrons"], 0)
        self.assertGreater(none_res["history"][-1]["cu_on_zn"], 0)

        self.assertEqual(wall_res["external_electrons"], 2)
        self.assertEqual(wall_res["history"][-1]["step_electrons"], 0)
        self.assertNotEqual(wall_res["history"][-1]["anode_charge"], 0)

        self.assertGreater(porous_res["external_electrons"], 20)
        self.assertEqual(porous_res["history"][-1]["anode_charge"], 0)
        self.assertEqual(porous_res["history"][-1]["cathode_charge"], 0)

    def test_exact_default_counts_and_every_step_conservation(self):
        for kind, expected in (("none", 0), ("impermeable", 2), ("porous", 80)):
            with self.subTest(kind=kind):
                result = simulate_daniell_cell(kind)
                self.assertEqual(result["external_electrons"], expected)
                cumulative = 0
                for row in result["history"]:
                    cumulative += row["step_electrons"]
                    self.assertEqual(row["external_electrons"], cumulative)
                    self.assertEqual(row["zn_metal"] + row["zn2_anode"] + row["zn2_cathode"], 140)
                    self.assertEqual(row["cu_metal"] + row["cu_on_zn"] + row["cu2_anode"] + row["cu2_cathode"], 60)
                    self.assertEqual(row["so4_anode"] + row["so4_cathode"], 80)
                    self.assertEqual(row["anode_charge"] + row["cathode_charge"], 0)
                    self.assertEqual(100 - row["zn_metal"], row["cu_metal"] - 20 + row["cu_on_zn"])
                    self.assertEqual(cumulative, 2 * (row["cu_metal"] - 20))
                    self.assertTrue(all(type(v) is int for v in row.values()))
                    self.assertTrue(all(v >= 0 for k, v in row.items() if k not in ("anode_charge", "cathode_charge")))
                    if kind == "porous":
                        self.assertEqual((row["anode_charge"], row["cathode_charge"]), (0, 0))

    def test_limiting_reagent_and_zero_inventory(self):
        for zn, cu in ((0, 5), (5, 0), (1, 7), (7, 3), (3, 3)):
            for kind in ("none", "impermeable", "porous"):
                with self.subTest(zn=zn, cu=cu, kind=kind):
                    result = simulate_daniell_cell(kind, steps=10,
                                                   initial_zn_metal=zn, initial_cu_ion=cu)
                    extent = min(zn, cu)
                    external = {"none": 0, "impermeable": min(1, extent), "porous": extent}[kind]
                    final = result["history"][-1]
                    self.assertEqual(result["external_electrons"], 2 * external)
                    self.assertEqual(zn - final["zn_metal"], extent if kind == "none" else external)
                    self.assertEqual(final["step_electrons"], 0)
                    self.assertTrue(result["conserved"])

    def test_registered_experiment_and_jsonl_preserve_actual_history(self):
        report = ffs.run_experiment("daniell-cell")
        self.assertEqual(report["id"], "E34")
        self.assertTrue(report["ok"], report["checks"])
        self.assertEqual(ffs.resolve("🔋"), "E34")
        for bad in ("1", None, True, -1, 0.5):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "initial_zn_metal"):
                ffs.run_experiment("E34", initial_zn_metal=bad)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "records.jsonl"
            self.assertEqual(ffs.main(["run", "E34", "--jsonl", str(path)]), 0)
            rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        self.assertEqual(len(rows), 60)
        for partition, expected in (("none", 0), ("impermeable", 2), ("porous", 80)):
            observed = [row for row in rows if row["run"] == partition]
            actual = simulate_daniell_cell(partition)["history"]
            self.assertEqual(observed, [
                {"id": "E34", "slug": "daniell-cell", "run": partition, **row} for row in actual])
            self.assertEqual(observed[-1]["external_electrons"], expected)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_daniell_cell("unknown")
        with self.assertRaises(ValueError):
            simulate_daniell_cell("porous", steps=0)
        for key in ("steps", "initial_zn_metal", "initial_cu_metal", "initial_zn_ion", "initial_cu_ion"):
            for bad in (-1, 0.5, 1.0, True, False, None, "2", float("nan"), float("inf")):
                with self.subTest(key=key, bad=bad), self.assertRaisesRegex(ValueError, key):
                    simulate_daniell_cell("porous", **{key: bad})


if __name__ == "__main__":
    unittest.main()
