"""Unit tests for fluidlib.vacuum_fill_sim."""

import unittest

from fluidlib.vacuum_fill_sim import simulate_vacuum_fill


class VacuumFillSimTests(unittest.TestCase):
    def test_enthalpy_conservation_and_equilibration_temperature(self) -> None:
        res = simulate_vacuum_fill(300.0, gamma=1.4, tau_s=1.0, dt_s=0.05, steps=200)
        self.assertLess(res["max_rel_enthalpy_err"], 1e-14)
        self.assertAlmostEqual(res["temp_final_k"], 420.0, places=9)
        self.assertGreater(res["pressure_ratio"], 0.99)

    def test_invalid_inputs_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_vacuum_fill(0.0)
        with self.assertRaises(ValueError):
            simulate_vacuum_fill(300.0, gamma=1.0)
        with self.assertRaises(ValueError):
            simulate_vacuum_fill(300.0, steps=True)  # type: ignore[arg-type]


if __name__ == "__main__":
    unittest.main()
