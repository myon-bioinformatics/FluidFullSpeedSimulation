"""Acceptance and still-projection checks for the hydrogen orbitals."""
import unittest
from pathlib import Path

from fluidlib.hydrogen_orbital_guide import LESSON_STEPS, hydrogen_lesson_records, hydrogen_state_frames
from fluidlib.hydrogen_orbital_sim import simulate_hydrogen_orbitals
from fluidlib.ssis_fresnel_afir_bind import load_hydrogen_orbital_reference
from scripts.hydrogen_orbitals import DOC, observations, report


class HydrogenOrbitalSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_hydrogen_orbital_reference()
        self.assertEqual(Path(ref.__file__).resolve(), root / "vendor/ssis_hydrogen_orbital_reference.py")
        self.assertEqual(ref.hydrogen_orbital_facts()["figure_state_count"], 20)

    def test_equator_and_radial_nodes(self) -> None:
        res = simulate_hydrogen_orbitals()
        self.assertEqual(res["figure_state_count"], 20)
        self.assertEqual(res["blank_count"], 7)
        self.assertEqual(res["kept_count"], 13)
        self.assertTrue(res["equator_separates_states"])
        self.assertEqual(res["radial_nodes_410"], 2)
        self.assertEqual(res["radial_nodes_433"], 0)
        self.assertFalse(res["animation_played"])

    def test_still_records_and_document(self) -> None:
        res = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(hydrogen_lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(hydrogen_state_frames(res)[0]), ["frames"])
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, res), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
