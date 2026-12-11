import unittest

from fluidlib.organs import simulate_ear, simulate_eye, simulate_heart


class OrganModelsTests(unittest.TestCase):
    def test_heart_ear_and_eye_models(self):
        heart = simulate_heart(hr_bpm=72.0, sv_ml=70.0)
        self.assertTrue(heart["conserved"])
        self.assertAlmostEqual(heart["cardiac_output_l_min"], 5.04, places=6)

        ear = simulate_ear(frequency_hz=440.0, amplitude_pct=60.0)
        self.assertEqual(ear["cochlea_region"], "middle")

        eye_dim = simulate_eye(brightness_pct=10.0, wavelength_nm=450.0)
        eye_bright = simulate_eye(brightness_pct=90.0, wavelength_nm=650.0)
        self.assertGreater(eye_dim["pupil_mm"], eye_bright["pupil_mm"])
        self.assertEqual(eye_dim["dominant_cone"], "S")
        self.assertEqual(eye_bright["dominant_cone"], "L")

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_heart(hr_bpm=0.0)
        with self.assertRaises(ValueError):
            simulate_ear(frequency_hz=-10.0)
        with self.assertRaises(ValueError):
            simulate_eye(wavelength_nm=100.0)


if __name__ == "__main__":
    unittest.main()
