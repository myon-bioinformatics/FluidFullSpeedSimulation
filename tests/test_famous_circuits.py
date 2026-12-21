"""Famous Circuits discrete acceptance and still-projection checks."""

import json
import unittest

from fluidlib.famous_circuits_guide import (
    CIRCUIT_CARDS,
    circuit_state_frames,
    circuits_board,
    circuits_lesson_frames,
)
from fluidlib.famous_circuits_sim import (
    ideal_full_wave_rectifier,
    simulate_famous_circuit_cases,
    wheatstone_bridge,
)
from scripts.famous_circuits import DOC


class FamousCircuitsSimTests(unittest.TestCase):
    def test_balanced_bridge_is_zero(self) -> None:
        bal = wheatstone_bridge()
        self.assertAlmostEqual(bal["v_bridge_v"], 0.0, places=12)
        self.assertAlmostEqual(bal["balance_ratio_error"], 0.0, places=12)
        unb = wheatstone_bridge(r4_ohm=1500.0)
        self.assertGreater(abs(unb["v_bridge_v"]), 1e-9)

    def test_rectifier_is_even(self) -> None:
        pos = ideal_full_wave_rectifier(2.5, v_forward_v=0.7)
        neg = ideal_full_wave_rectifier(-2.5, v_forward_v=0.7)
        self.assertAlmostEqual(pos["v_out_v"], neg["v_out_v"], places=12)
        self.assertAlmostEqual(pos["v_out_v"], 1.8, places=12)

    def test_cases_expose_pairs(self) -> None:
        cases = simulate_famous_circuit_cases()
        self.assertEqual(set(cases), {"wheatstone", "rectifier"})


class FamousCircuitsDocsTests(unittest.TestCase):
    def test_board_and_lesson(self) -> None:
        self.assertEqual(len(CIRCUIT_CARDS), 4)
        board = circuits_board()
        self.assertEqual(len(board[0]["card-board"]["cards"]), 4)
        lesson = circuits_lesson_frames()
        self.assertEqual(len(lesson[0]["frames"]["frames"]), 4)
        packs = circuit_state_frames()
        self.assertEqual(len(packs), 2)

    def test_published_markdown(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertIn("Famous Circuits", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.famous_circuits import rich_markdown, template

        text = rich_markdown(toon=json)
        base, reproduction = template().split("## 再現手順", 1)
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
        from scripts.famous_circuits import rich_markdown

        text = rich_markdown(toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("card-board", text)


if __name__ == "__main__":
    unittest.main()
