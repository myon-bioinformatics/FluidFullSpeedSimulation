import unittest

from fluidlib.ac_transmission import simulate_ac_transmission


class AcTransmissionTests(unittest.TestCase):
    def test_step_up_by_10x_cuts_cycle_averaged_loss_by_100x(self):
        direct_100v = simulate_ac_transmission(1000.0, 100.0, 1.0, 2.0, steps=32)
        stepped_1000v = simulate_ac_transmission(1000.0, 100.0, 10.0, 2.0, steps=32)

        self.assertAlmostEqual(direct_100v["avg_power_in_w"], 1000.0, places=9)
        self.assertAlmostEqual(direct_100v["avg_loss_w"], 200.0, places=9)
        self.assertAlmostEqual(stepped_1000v["avg_loss_w"], 2.0, places=9)
        self.assertAlmostEqual(direct_100v["max_step_balance_error_w"], 0.0, places=12)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_ac_transmission(1000.0, 0.0, 1.0, 2.0)
        with self.assertRaises(ValueError):
            simulate_ac_transmission(1000.0, 100.0, 0.0, 2.0)
        with self.assertRaises(ValueError):
            simulate_ac_transmission(1000.0, 100.0, 1.0, 2.0, steps=2)


if __name__ == "__main__":
    unittest.main()
