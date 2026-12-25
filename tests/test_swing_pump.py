"""Acceptance and still-projection checks for swing pumping."""

import subprocess, sys, unittest
from pathlib import Path

from fluidlib.swing_pump_guide import swing_pump_state_frames
from fluidlib.swing_pump_sim import _ssis, simulate_swing_pump


class SwingPumpSimTests(unittest.TestCase):
    def test_vendor_is_the_pinned_copy(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_swing_pump_reference.py")

    def test_archimedes_api_survives_both_load_orders(self) -> None:
        root = Path(__file__).resolve().parents[1]
        script = '''
import sys
from pathlib import Path
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_submodule
from fluidlib.swing_pump_sim import simulate_swing_pump

order = sys.argv[1]
if order == "provider-first":
    provider = bind_ssis_submodule(
        "archimedes_buoyancy_reference",
        Path.cwd() / "vendor/ssis_archimedes_buoyancy_reference.py")
result = simulate_swing_pump()
import ssislib.archimedes_buoyancy_reference as archimedes
assert result["cycles_to_exceed_double"] == 5
if order == "provider-first":
    assert archimedes is provider
assert Path(archimedes.__file__).resolve() == Path.cwd() / "vendor/ssis_archimedes_buoyancy_reference.py"
assert archimedes.buoyant_force(1000, 0.001) == 9.80665
assert archimedes.apparent_weight(1, 1000, 0.001) == 0.0
assert archimedes.floating_equilibrium(500, 1000)["submerged_fraction"] == 0.5
try:
    archimedes.buoyant_force(1000, -0.001)
except ValueError:
    pass
else:
    raise AssertionError("negative displaced volume accepted")
'''
        for order in ("swing-first", "provider-first"):
            with self.subTest(order=order):
                run = subprocess.run(
                    [sys.executable, "-B", "-S", "-c", script, order],
                    cwd=root, text=True, capture_output=True, timeout=30,
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_bottom_stands_grow_the_amplitude_and_a_top_stand_does_not(self) -> None:
        res = simulate_swing_pump()
        self.assertLess(res["max_speed_error"], 1e-12)
        self.assertLess(res["max_angle_error"], 1e-12)
        self.assertTrue(res["top_stand_unchanged"])
        self.assertTrue(res["doubled"])
        self.assertEqual(res["cycles_to_exceed_double"], 5)
        four = simulate_swing_pump(cycles=4)
        self.assertFalse(four["doubled"])

    def test_still_frames_name_the_start_and_the_fifth_cycle(self) -> None:
        records = swing_pump_state_frames()
        text = str(records)
        self.assertIn("開始", text)
        self.assertIn("5 回目", text)
