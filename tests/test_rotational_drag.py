"""Acceptance and still-projection checks for rigid-rotor linear drag."""

import json
import unittest
from pathlib import Path

from fluidlib.rotational_drag_guide import (
    LESSON_STEPS,
    drag_label_bento,
    drag_lesson_records,
    drag_stages_board,
    drag_table_frames,
    vacuum_vs_positive_compare,
)
from fluidlib.rotational_drag_sim import (
    energy_spatial_record,
    simulate_rotational_drag,
    simulate_zero_and_positive_drag,
)
from fluidlib.ssis_fresnel_afir_bind import load_rigid_rotor_reference
from scripts.rotational_drag import DOC, observations, report


class RotationalDragSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = load_rigid_rotor_reference()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_rigid_rotor_linear_drag_reference.py",
        )
        facts = ref.rigid_rotor_linear_drag_facts()
        self.assertEqual(facts["ode"], "I dω/dt = -b ω")
        self.assertFalse(facts["strong_wind_is_vacuum_limit"])
        self.assertFalse(facts["golden_spin_conserves_energy"])
        vacuum = ref.rigid_rotor_vacuum_limit(2.0, omega0_rad_s=5.0)
        self.assertEqual(vacuum["omega_rad_s"], 5.0)

    def test_zero_drag_stays_constant(self) -> None:
        res = simulate_rotational_drag(drag_b=0.0)
        self.assertTrue(res["zero_drag_constant"])
        self.assertTrue(res["energy_matches_closed"])
        self.assertLessEqual(res["max_zero_omega_abs"], res["zero_drag_tol"])
        self.assertLessEqual(res["max_zero_energy_abs"], res["zero_drag_tol"])
        self.assertAlmostEqual(res["final_omega_rad_s"], res["omega0_rad_s"], places=12)
        self.assertAlmostEqual(res["final_energy_j"], res["energy0_j"], places=12)
        self.assertFalse(res["animation_played"])

    def test_positive_drag_decays_near_closed_form(self) -> None:
        res = simulate_rotational_drag(drag_b=0.2)
        self.assertTrue(res["positive_drag_decayed"])
        self.assertTrue(res["energy_matches_closed"])
        self.assertLess(res["final_energy_j"], res["energy0_j"])
        self.assertLess(res["max_energy_rel_err"], res["energy_rel_tol"])
        self.assertFalse(res["strong_wind_is_vacuum_limit"])
        self.assertFalse(res["golden_spiral_stops_decay"])
        self.assertFalse(res["golden_ratio_in_drag_law"])

    def test_strong_wind_is_not_zero_drag(self) -> None:
        pack = simulate_zero_and_positive_drag()
        self.assertTrue(pack["vacuum_accepted"])
        self.assertTrue(pack["positive_accepted"])
        self.assertTrue(pack["strong_wind_decayed"])
        self.assertFalse(pack["strong_wind_is_vacuum_limit"])
        self.assertGreater(pack["strong_wind"]["drag_b"], 0.0)
        self.assertLess(pack["strong_wind"]["final_energy_j"], pack["vacuum"]["final_energy_j"])
        self.assertFalse(pack["golden_spiral_stops_decay"])

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_rotational_drag(inertia_kg_m2=0.0)
        with self.assertRaises(ValueError):
            simulate_rotational_drag(drag_b=-0.1)
        with self.assertRaises(ValueError):
            simulate_rotational_drag(steps=4)

    def test_spatial_records_are_energy(self) -> None:
        pack = observations()
        vacuum = energy_spatial_record(pack["vacuum"], title="真空のエネルギー")
        positive = energy_spatial_record(pack["positive"], title="正の抵抗のエネルギー")
        self.assertEqual(vacuum["elements"][0]["name"], "energy")
        self.assertEqual(len(vacuum["elements"][0]["points"]), 41)
        self.assertEqual(len(positive["elements"][0]["points"]), 41)
        self.assertAlmostEqual(
            vacuum["elements"][0]["points"][0][1],
            vacuum["elements"][0]["points"][-1][1],
            places=12,
        )
        self.assertLess(
            positive["elements"][0]["points"][-1][1],
            positive["elements"][0]["points"][0][1],
        )


class RotationalDragDocsTests(unittest.TestCase):
    def test_lesson_has_four_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 4)
        records = drag_lesson_records()
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = drag_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        pack = observations()
        board = drag_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        frames = drag_table_frames(pack)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = vacuum_vs_positive_compare(pack)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = drag_label_bento(pack)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, observations()), source)
        self.assertIn("I dω/dt = -b ω", source)
        self.assertIn("強い風をゼロ抵抗とはしない", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.rotational_drag import DOC, observations, report, rich_markdown, template

        res = observations()
        text = rich_markdown(res, toon=json)
        base, reproduction = report(template(), res).split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)
        self.assertIn("## 静止投影", DOC.read_text(encoding="utf-8"))
        self.assertIn("## 再現手順", DOC.read_text(encoding="utf-8"))
        self.assertIn("```toon", DOC.read_text(encoding="utf-8"))

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.rotational_drag import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("spatial", text)
        self.assertNotIn(".gif", text)


if __name__ == "__main__":
    unittest.main()
