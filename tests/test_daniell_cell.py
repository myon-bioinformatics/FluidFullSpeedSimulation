import unittest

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

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_daniell_cell("unknown")
        with self.assertRaises(ValueError):
            simulate_daniell_cell("porous", steps=0)


if __name__ == "__main__":
    unittest.main()
