"""Acceptance and still-projection checks for Symbolic Syntax."""

import unittest
from pathlib import Path

from fluidlib.symbolic_syntax_guide import (
    LESSON_STEPS,
    SYMBOLIC_SYNTAX_STEPS,
    energy_compare,
    nucleon_charge_compare,
    numeric_frames,
    symbolic_syntax_lesson_records,
    symbolic_syntax_stages_board,
)
from fluidlib.symbolic_syntax_sim import (
    _ssis,
    energy_bar_state,
    higgs_spatial_record,
    simulate_symbolic_syntax,
    wave_spatial_record,
)
from scripts.symbolic_syntax import DOC, RICH, observations, report


class SymbolicSyntaxSimTests(unittest.TestCase):
    def test_ssis_vendor_forward(self) -> None:
        root = Path(__file__).resolve().parents[1]
        ref = _ssis()
        self.assertEqual(
            Path(ref.__file__).resolve(),
            root / "vendor/ssis_symbolic_syntax_reference.py",
        )
        self.assertEqual(len(ref.SYMBOL_CATALOG), 10)
        self.assertAlmostEqual(ref.nucleon_charge("uud"), 1.0, places=12)
        self.assertAlmostEqual(ref.nucleon_charge("udd"), 0.0, places=12)

    def test_nucleon_and_wave_and_higgs_acceptance(self) -> None:
        res = simulate_symbolic_syntax(sample_count=5, path_samples=32)
        self.assertEqual(res["catalog_count"], 10)
        self.assertEqual(res["catalog_count_error"], 0)
        self.assertLess(res["proton_charge_error"], 1e-12)
        self.assertLess(res["neutron_charge_error"], 1e-12)
        self.assertLess(res["max_lambda_k_residual"], 1e-12)
        self.assertLess(res["max_lagrangian_error"], 1e-12)
        self.assertLess(res["max_hamiltonian_error"], 1e-12)
        self.assertLess(res["c_error"], 1e-3)
        self.assertLess(res["higgs_vev_residual"], 1e-12)
        self.assertEqual(len(res["samples"]), 5)
        bars = energy_bar_state(res)
        self.assertEqual(set(bars), {"T", "V", "L", "H"})

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            simulate_symbolic_syntax(wavelengths_m=())
        with self.assertRaises(ValueError):
            simulate_symbolic_syntax(path_samples=4)
        with self.assertRaises(ValueError):
            simulate_symbolic_syntax(higgs_mu2=-1.0)

    def test_spatial_records(self) -> None:
        res = observations()
        wave = wave_spatial_record(res, series_index=0)
        names = [el["name"] for el in wave["elements"]]
        self.assertEqual(names, ["sin(kx)", "λ bracket"])
        self.assertEqual(len(wave["elements"][0]["points"]), 65)
        self.assertIn("λ", wave["anchors"])
        higgs = higgs_spatial_record(res)
        self.assertEqual(higgs["elements"][0]["name"], "V(φ)")
        self.assertIn("+VEV", higgs["anchors"])
        self.assertIn("−VEV", higgs["anchors"])
        self.assertEqual(len(higgs["elements"][0]["points"]), 65)


class SymbolicSyntaxDocsTests(unittest.TestCase):
    def test_lesson_has_acceptance_still_steps(self) -> None:
        self.assertEqual(len(SYMBOLIC_SYNTAX_STEPS), 10)
        self.assertEqual(len(LESSON_STEPS), 6)
        records = symbolic_syntax_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        self.assertEqual(len(records[0]["frames"]["frames"]), 6)

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = symbolic_syntax_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 10)
        frames = numeric_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = nucleon_charge_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        energy = energy_compare(res)
        self.assertEqual(list(energy[0]), ["compare"])
        blob = str(board) + str(frames) + str(duel) + str(energy)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("Symbolic Syntax", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("`< 1e-12`", source)

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.symbolic_syntax import rich_markdown

        text = rich_markdown(DOC.read_text(encoding="utf-8"), observations(), toon=toon)
        self.assertEqual(text, RICH.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
