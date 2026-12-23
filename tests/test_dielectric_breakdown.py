"""Acceptance checks for the discrete dielectric-breakdown model."""

import unittest
from pathlib import Path

from fluidlib.dielectric_breakdown_sim import simulate_dielectric_breakdown, solve_potential
from fluidlib.ssis_fresnel_afir_bind import load_dielectric_breakdown_reference


class DielectricBreakdownSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_dielectric_breakdown_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_dielectric_breakdown_reference.py",
        )
        self.assertAlmostEqual(ref.empty_gap_field_magnitude(1.0, 0.0, 1.0), 1.0, places=12)
        facts = ref.dielectric_breakdown_display_facts()
        self.assertFalse(facts["channel_field_has_closed_form"])

    def test_empty_gap_matches_closed_form_and_channel_does_not(self) -> None:
        result = simulate_dielectric_breakdown()
        self.assertTrue(result["empty_gap_accepted"])
        self.assertLess(result["empty_phi_error"], 2e-3)
        self.assertTrue(result["channel_leaves_closed_form"])
        self.assertTrue(result["eta4_more_concentrated"])
        self.assertFalse(result["animation_played"])
        self.assertFalse(result["video_prints_grid"])
        self.assertGreater(result["steps_grown"], 0)
        again = simulate_dielectric_breakdown()
        self.assertEqual(result["grown"], again["grown"])

    def test_seeded_rectangular_grid_satisfies_physical_laplacian(self) -> None:
        for nx, ny in ((21, 31), (31, 21)):
            with self.subTest(nx=nx, ny=ny):
                seed = (nx // 2, ny - 6)
                phi = solve_potential(nx=nx, ny=ny, channel={seed}, iterations=5000)
                dx = 1 / (nx - 1)
                dy = 1 / (ny - 1)
                self.assertEqual(phi[seed[1]][seed[0]], 1.0)
                self.assertEqual(phi[0], [0.0] * nx)
                self.assertEqual(phi[-1], [1.0] * nx)
                residual = max(
                    abs(
                        (phi[y][x - 1] - 2 * phi[y][x] + phi[y][x + 1]) / dx**2
                        + (phi[y - 1][x] - 2 * phi[y][x] + phi[y + 1][x]) / dy**2
                    )
                    for y in range(1, ny - 1)
                    for x in range(1, nx - 1)
                    if (x, y) != seed
                )
                self.assertLess(residual, 1e-5)

    def test_invalid_grid_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            solve_potential(nx=3, ny=9)
        with self.assertRaises(ValueError):
            simulate_dielectric_breakdown(eta=-1.0)


if __name__ == "__main__":
    unittest.main()
