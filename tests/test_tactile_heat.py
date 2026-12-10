import unittest

from fluidlib.tactile_heat import simulate_tactile_heat


class TactileHeatTests(unittest.TestCase):
    def test_conserves_thermal_energy_and_shows_conductance_spike(self):
        wood = simulate_tactile_heat(surface_temp_c=15.0, conductance=0.05, steps=20)
        metal = simulate_tactile_heat(surface_temp_c=15.0, conductance=0.4, steps=20)
        hot = simulate_tactile_heat(surface_temp_c=50.0, conductance=0.3, steps=20)

        self.assertLess(wood["energy_error"], 1e-12)
        self.assertLess(metal["energy_error"], 1e-12)
        self.assertLess(metal["initial_flux"], wood["initial_flux"])  # more negative = colder feel
        self.assertGreater(hot["initial_flux"], 0.0)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_tactile_heat(probe_capacity=0.0)
        with self.assertRaises(ValueError):
            simulate_tactile_heat(conductance=5.0, probe_capacity=1.0)
        with self.assertRaises(ValueError):
            simulate_tactile_heat(steps=0)


if __name__ == "__main__":
    unittest.main()
