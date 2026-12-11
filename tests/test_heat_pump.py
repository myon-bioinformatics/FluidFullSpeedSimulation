import json
import math
import unittest
from pathlib import Path

from fluidlib import load_thermal_reference
from fluidlib.heat_pump import simulate_heat_pump


class HeatPumpCycleTests(unittest.TestCase):
    def test_first_law_energy_balance_and_stages(self):
        res = simulate_heat_pump(q_cold_w=2800.0, work_w=700.0, q_hot_w=3500.0)
        self.assertTrue(res["energy_conserved"])
        self.assertTrue(res["second_law_satisfied"])
        self.assertEqual(res["q_hot_w"], 3500.0)
        self.assertEqual(res["cop_cooling"], 4.0)
        self.assertEqual(res["cop_heating"], 5.0)
        self.assertLess(res["cop_cooling"], res["carnot_cop_limit"])
        self.assertEqual(res["stages_c"], {"evaporator_out": 5.0, "compressor_out": 65.0,
                                          "condenser_out": 40.0, "expansion_out": 5.0})
        self.assertEqual(json.loads(json.dumps(res, allow_nan=False)), res)
        self.assertEqual(simulate_heat_pump(), res)
        with self.assertRaisesRegex(ValueError, "first law"):
            simulate_heat_pump(q_hot_w=3499.0)

    def test_ssis_reference_and_reversible_boundary(self):
        reference = load_thermal_reference()
        root = Path(__file__).resolve().parents[1]
        self.assertEqual(Path(reference.__file__).resolve(), root / "vendor/ssis_thermal_reference.py")
        lock = json.loads((root / "vendor.lock.json").read_text(encoding="utf-8"))
        entry, = (row for row in lock["files"] if row["destination"] == "vendor/ssis_thermal_reference.py")
        self.assertEqual(entry["repository"], "myon-bioinformatics/SciSeqInfSuites")
        self.assertEqual(entry["source"], "ssislib/thermal_reference.py")
        for indoor, outdoor in ((27.0, 35.0), (20.0, 30.0), (0.0, 35.0)):
            with self.subTest(indoor=indoor, outdoor=outdoor):
                kwargs = {"t_indoor_c": indoor, "t_outdoor_c": outdoor, "t_evap_c": indoor - 5}
                heating = reference.carnot_heating_cop(indoor, outdoor)
                cooling = (indoor + 273.15) / (outdoor - indoor)
                res = simulate_heat_pump(**kwargs, work_w=2800.0 / cooling)
                self.assertAlmostEqual(res["carnot_cop_limit"], cooling)
                self.assertEqual(res["carnot_heating_cop_limit"], heating)
                self.assertAlmostEqual(res["cop_heating"], res["cop_cooling"] + 1)
                self.assertAlmostEqual(res["cop_cooling"], cooling)
                self.assertTrue(res["second_law_satisfied"])
                with self.assertRaisesRegex(ValueError, "second law"):
                    simulate_heat_pump(**kwargs, work_w=2800.0 / cooling * (1 - 1e-8))
        self.assertAlmostEqual(simulate_heat_pump()["carnot_cop_limit"], 37.51875)
        with self.assertRaisesRegex(ValueError, "second law"):
            simulate_heat_pump(work_w=50.0, q_hot_w=2850.0)

    def test_zero_cooling(self):
        res = simulate_heat_pump(q_cold_w=0.0)
        self.assertEqual(res["cop_cooling"], 0.0)
        self.assertEqual(res["cop_heating"], 1.0)
        self.assertEqual(res["q_hot_w"], res["work_w"])

    def test_rejects_temperature_boundaries(self):
        for kwargs in ({"t_outdoor_c": 27}, {"t_outdoor_c": 26}, {"t_evap_c": 27},
                       {"t_cond_c": 35}, {"t_cond_c": 34}, {"t_comp_c": 40}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_heat_pump(**kwargs)
        for name in ("t_indoor_c", "t_outdoor_c", "t_evap_c", "t_cond_c", "t_comp_c"):
            for value in (-273.15, -274, math.nan, math.inf, -math.inf, True, "30", 10**1000):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    simulate_heat_pump(**{name: value})

    def test_rejects_invalid_power(self):
        for kwargs in ({"work_w": 0}, {"work_w": -1}, {"q_cold_w": -1},
                       {"q_hot_w": -1}, {"q_cold_w": 1e308, "work_w": 1e308},
                       {"work_w": math.ulp(0.0)}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                simulate_heat_pump(**kwargs)
        for name in ("q_cold_w", "work_w", "q_hot_w"):
            for value in (math.nan, math.inf, -math.inf, True, "30", 10**1000):
                with self.subTest(name=name, value=value), self.assertRaises(ValueError):
                    simulate_heat_pump(**{name: value})


if __name__ == "__main__":
    unittest.main()
