"""Conserved concentration counts and still-projection checks."""

import json, unittest

from fluidlib.concentration_guide import (
    concentration_lesson_frames,
    concentration_state_frames,
)
from fluidlib.concentration_particles_sim import (
    concentration_from_counts,
    simulate_concentration_cases,
)
from scripts.concentration_formulas import DOC


class ConcentrationSimTests(unittest.TestCase):
    def test_particle_and_mass_conservation(self) -> None:
        row = concentration_from_counts(
            solute_particles=5,
            solvent_particles=95,
            volume_l=1.0,
            solvent_kg=1.0,
            solute_mass_kg=0.1,
            solvent_mass_kg=0.9,
        )
        self.assertEqual(row["total_particles"], 100.0)
        self.assertAlmostEqual(row["mass_solution_kg"], 1.0, places=12)
        self.assertAlmostEqual(row["mole_fraction"], 0.05, places=12)
        self.assertAlmostEqual(row["mass_percent"], 10.0, places=12)

    def test_two_cases(self) -> None:
        cases = simulate_concentration_cases()
        self.assertLess(cases["薄い"]["molarity_mol_l"], cases["濃い"]["molarity_mol_l"])


class ConcentrationDocsTests(unittest.TestCase):
    def test_lesson_and_states(self) -> None:
        lesson = concentration_lesson_frames()
        self.assertEqual(len(lesson[0]["frames"]["frames"]), 4)
        frames = concentration_state_frames()
        self.assertEqual(len(frames[0]["frames"]["frames"]), 2)

    def test_published_markdown(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertIn("四つの濃度", source)
        self.assertIn("## 静止投影", source)
        self.assertIn("## 再現手順", source)
        self.assertIn("```toon", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.concentration_formulas import rich_markdown, template

        text = rich_markdown(toon=json)
        base, reproduction = template().split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.concentration_formulas import rich_markdown

        text = rich_markdown(toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
