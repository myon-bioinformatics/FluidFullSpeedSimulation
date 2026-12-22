"""Discrete acceptance for the radar echo figure."""
import unittest

from fluidlib.radar_echo_sim import simulate_radar_echo


class RadarEchoSimTests(unittest.TestCase):
    def test_discrete_acceptance(self) -> None:
        res = simulate_radar_echo()
        self.assertTrue(all(error == 0.0 for error in res["range_errors_km"]))
        self.assertEqual(res["echo_200us_km"], 29.98)
        self.assertEqual(round(res["unambiguous_km"]), 150)
        self.assertEqual(res["pulse_cycles"], 3000.0)
        self.assertEqual(res["prf_hz"], 1000.0)
        self.assertNotEqual(res["prf_hz"], res["carrier_hz"])
        self.assertFalse(res["animation_played"])


if __name__ == "__main__":
    unittest.main()
