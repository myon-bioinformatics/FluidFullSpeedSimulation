import unittest

from fluidlib.nephron import simulate_nephron


class NephronFiltrationTests(unittest.TestCase):
    def test_two_stage_kidney_keeps_glucose_and_excretes_urea_with_exact_conservation(self):
        kidney = simulate_nephron("filtration_reabsorption", water_filtered_l=180, reabsorb_pct=99)
        self.assertTrue(kidney["conserved"])
        self.assertEqual(kidney["reabsorbed_water_l"], 178)
        self.assertEqual(kidney["urine_water_l"], 2)
        self.assertEqual(kidney["urine_glucose"], 0)
        self.assertEqual(kidney["urine_urea"], 100)
        self.assertEqual(kidney["blood_protein"], 100)

        mesh_pass = simulate_nephron("mesh_pass_urea")
        self.assertTrue(mesh_pass["conserved"])
        self.assertEqual(mesh_pass["urine_glucose"], 100)

        mesh_block = simulate_nephron("mesh_block_glucose")
        self.assertTrue(mesh_block["conserved"])
        self.assertEqual(mesh_block["urine_urea"], 0)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_nephron("unknown")
        with self.assertRaises(ValueError):
            simulate_nephron(water_filtered_l=0)
        with self.assertRaises(ValueError):
            simulate_nephron(reabsorb_pct=101)


if __name__ == "__main__":
    unittest.main()
