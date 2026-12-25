"""Acceptance and still-projection checks for vacuum Maxwell → c."""

import json
import unittest

from spatial_assertions import portfolio_toon

from fluidlib.maxwell_vacuum_wave_guide import (
    MAXWELL_C_STEPS,
    maxwell_c_lesson_records,
    maxwell_c_stages_board,
    numeric_frames,
    wavelength_compare,
)
from fluidlib.maxwell_vacuum_wave_sim import (
    em_wave_spatial_record,
    plane_wave_sample,
    simulate_maxwell_vacuum_wave,
    vacuum_light_speed,
)
from scripts.maxwell_vacuum_wave import DOC, observations, report, rich_markdown, template


class MaxwellVacuumWaveSimTests(unittest.TestCase):
    def test_c_from_vacuum_constants(self) -> None:
        c = vacuum_light_speed()
        self.assertAlmostEqual(c, 299792458.0, delta=100.0)
        with self.assertRaises(ValueError):
            vacuum_light_speed(mu0=0.0)
        with self.assertRaises(ValueError):
            vacuum_light_speed(eps0=-1.0)

    def test_phase_speed_independent_of_wavelength(self) -> None:
        res = simulate_maxwell_vacuum_wave(sample_count=5, path_samples=32)
        self.assertEqual(res["wavelength_count"], 3)
        self.assertEqual(len(res["samples"]), 5)
        self.assertLess(res["max_phase_speed_error"], 1e-9)
        self.assertLess(res["max_e_over_b_error"], 1e-12)
        self.assertLess(res["max_phase_mismatch"], 1e-12)
        speeds = {round(item["phase_speed_mps"], 9) for item in res["series"]}
        self.assertEqual(speeds, {round(res["c_mps"], 9)})
        self.assertEqual(res["axis"], "step")
        steps = [row["step"] for row in res["samples"]]
        self.assertEqual(steps, list(range(len(steps))))
        self.assertTrue(all(later > earlier for earlier, later in zip(steps, steps[1:])))
        first = res["series"][0]
        self.assertAlmostEqual(first["rate_per_s"] * first["period_s"], 1.0, places=12)
        self.assertIsNone(res["samples"][0]["rate"])
        self.assertIsNone(res["samples"][0]["rate_per_s"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_maxwell_vacuum_wave(wavelengths_m=())
        with self.assertRaises(ValueError):
            simulate_maxwell_vacuum_wave(path_samples=4)
        with self.assertRaises(ValueError):
            plane_wave_sample(0.0, 0.0, wavelength_m=-1.0, c_mps=1.0)

    def test_spatial_record_has_e_and_b_polylines(self) -> None:
        spatial = em_wave_spatial_record(observations(), series_index=0)
        names = [el["name"] for el in spatial["elements"]]
        self.assertEqual(names, ["E_y", "c·B_z"])
        self.assertEqual(len(spatial["elements"][0]["points"]), 65)


class MaxwellVacuumWaveDocsTests(unittest.TestCase):
    def test_lesson_has_five_still_steps(self) -> None:
        self.assertEqual(len(MAXWELL_C_STEPS), 5)
        records = maxwell_c_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 5)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = maxwell_c_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = wavelength_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        self.assertNotIn("gif-series", str(board) + str(frames) + str(duel))

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("光速", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("`< 1e-12`", source)

    def test_canonical_export_keeps_reproduction_and_history(self) -> None:
        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(), res).split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertIn("299792458.011", text)
        self.assertIn("299792458.0", text)
        self.assertIn("675b263bfc8a5ce004dd716a47ff96375ca2e4e9", text)
        self.assertIn("dcc254ac9b985339894da7b5218f06c95a7034c4", text)
        self.assertAlmostEqual(res["c_mps"], 299792458.0, delta=1e-5)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))

    def test_rich_export(self) -> None:
        toon = portfolio_toon(self)
        from scripts.maxwell_vacuum_wave import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
