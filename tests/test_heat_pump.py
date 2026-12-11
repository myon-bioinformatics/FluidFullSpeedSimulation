import unittest

from fluidlib.heat_pump import simulate_heat_pump


class HeatPumpCycleTests(unittest.TestCase):
    def test_first_law_energy_balance_and_stages(self):
        res = simulate_heat_pump(q_cold_w=2800.0, work_w=700.0, t_indoor_c=27.0, t_outdoor_c=35.0)
        self.assertTrue(res["energy_conserved"])
        self.assertAlmostEqual(res["q_hot_w"], 3500.0, places=9)
        self.assertAlmostEqual(res["cop_cooling"], 4.0, places=9)
        self.assertLess(res["cop_cooling"], res["carnot_cop_limit"])
        self.assertEqual(res["stages_c"]["evaporator_out"], 5.0)
        self.assertEqual(res["stages_c"]["compressor_out"], 65.0)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_heat_pump(work_w=0.0)
        with self.assertRaises(ValueError):
            simulate_heat_pump(t_evap_c=30.0, t_indoor_c=27.0)
        with self.assertRaises(ValueError):
            simulate_heat_pump(t_comp_c=30.0, t_outdoor_c=35.0)


if __name__ == "__main__":
    unittest.main()
