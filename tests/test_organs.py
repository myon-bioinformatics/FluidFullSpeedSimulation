import unittest

from fluidlib.organs import simulate_ear, simulate_eye, simulate_heart, simulate_liver, simulate_lungs


class OrganModelsTests(unittest.TestCase):
    def test_heart_ear_eye_lungs_and_liver_models(self):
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

        lungs = simulate_lungs(rr_per_min=15.0, tidal_ml=500.0)
        self.assertAlmostEqual(lungs["minute_ventilation_l_min"], 7.5, places=6)
        self.assertAlmostEqual(lungs["alveolar_ventilation_l_min"], 5.25, places=6)

        liver = simulate_liver(intake_g=60.0, buffer_pct=60.0)
        self.assertTrue(liver["conserved"])
        self.assertAlmostEqual(liver["stored_glycogen_g"], 36.0, places=6)
        self.assertAlmostEqual(liver["released_glucose_g"], 24.0, places=6)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_heart(hr_bpm=0.0)
        with self.assertRaises(ValueError):
            simulate_ear(frequency_hz=-10.0)
        with self.assertRaises(ValueError):
            simulate_eye(wavelength_nm=100.0)
        with self.assertRaises(ValueError):
            simulate_lungs(tidal_ml=100.0, dead_space_ml=150.0)
        with self.assertRaises(ValueError):
            simulate_liver(buffer_pct=120.0)


if __name__ == "__main__":
    unittest.main()
