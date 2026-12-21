"""Acceptance and still-projection checks for negative-Poisson lattice stills."""

import json
import unittest

from fluidlib.negative_poisson_guide import (
    LESSON_STEPS,
    paper_label_bento,
    poisson_lesson_records,
    poisson_stages_board,
    poisson_table_frames,
    widen_vs_thin_compare,
)
from fluidlib.negative_poisson_sim import (
    PAPER_DATASET_SIZE,
    PAPER_POISSON_A,
    PAPER_POISSON_B,
    compress_lattice,
    printed_poisson_ratio,
    rhombus_width,
    simulate_negative_poisson,
    width_spatial_record,
)
from scripts.negative_poisson import DOC, observations, report


class NegativePoissonSimTests(unittest.TestCase):
    def test_three_lattices_under_equal_compression(self) -> None:
        res = simulate_negative_poisson()
        self.assertTrue(res["widen_accepted"])
        self.assertTrue(res["barely_accepted"])
        self.assertTrue(res["thin_accepted"])
        self.assertGreater(res["lattices"]["widen"]["delta_width"], 0.0)
        self.assertEqual(res["lattices"]["barely"]["delta_width"], 0.0)
        self.assertLess(res["lattices"]["thin"]["delta_width"], 0.0)
        self.assertLess(res["widen_ratio"], 0.0)
        self.assertEqual(res["barely_ratio"], 0.0)
        self.assertGreater(res["thin_ratio"], 0.0)
        self.assertAlmostEqual(res["thin_ratio"], 1.0, places=12)
        self.assertGreater(res["widen_engineering"], 0.0)
        self.assertEqual(res["barely_engineering"], 0.0)
        self.assertLess(res["thin_engineering"], 0.0)

    def test_paper_values_are_external_labels(self) -> None:
        res = simulate_negative_poisson()
        self.assertEqual(res["paper_poisson_a"], PAPER_POISSON_A)
        self.assertEqual(res["paper_poisson_b"], PAPER_POISSON_B)
        self.assertEqual(res["paper_dataset_size"], PAPER_DATASET_SIZE)
        self.assertFalse(res["paper_values_are_model_results"])
        self.assertFalse(res["search_rerun"])
        self.assertFalse(res["printing_in_video"])
        self.assertNotAlmostEqual(res["widen_ratio"], PAPER_POISSON_A, places=2)
        self.assertNotAlmostEqual(res["thin_ratio"], PAPER_POISSON_B, places=2)

    def test_printed_ratio_is_horizontal_over_vertical(self) -> None:
        self.assertEqual(printed_poisson_ratio(0.2, -0.1), -2.0)
        with self.assertRaises(ValueError):
            printed_poisson_ratio(0.1, 0.0)
        with self.assertRaises(ValueError):
            rhombus_width(2.0)
        with self.assertRaises(ValueError):
            compress_lattice("unknown")
        with self.assertRaises(ValueError):
            simulate_negative_poisson(strain=1.0)

    def test_spatial_record_has_three_polylines(self) -> None:
        record = width_spatial_record(observations())
        names = [element["name"] for element in record["elements"]]
        self.assertEqual(names, ["widen", "barely", "thin"])
        self.assertEqual(len(record["elements"][0]["points"]), 5)


class NegativePoissonDocsTests(unittest.TestCase):
    def test_lesson_has_five_still_steps(self) -> None:
        self.assertEqual(len(LESSON_STEPS), 5)
        records = poisson_lesson_records()
        self.assertEqual(list(records[0]), ["frames"])
        self.assertTrue(records[0]["frames"].get("guide"))
        tabs = poisson_lesson_records(guide=False, tabs=True)
        self.assertTrue(tabs[0]["frames"].get("tabs"))

    def test_still_projection_helpers(self) -> None:
        res = observations()
        board = poisson_stages_board()
        self.assertEqual(list(board[0]), ["card-board"])
        self.assertEqual(len(board[0]["card-board"]["cards"]), 5)
        frames = poisson_table_frames(res)
        self.assertEqual(list(frames[0]), ["frames"])
        duel = widen_vs_thin_compare(res)
        self.assertEqual(list(duel[0]), ["compare"])
        bento = paper_label_bento(res)
        self.assertEqual(list(bento[0]), ["bento"])
        blob = str(board) + str(frames) + str(duel) + str(bento)
        self.assertNotIn("gif-series", blob)

    def test_published_markdown_matches_observations(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        res = observations()
        self.assertEqual(report(source, res), source)
        self.assertIn("ポアソン", source)
        self.assertNotIn("gif-series", source)
        self.assertIn("965,736", source)
        self.assertIn("3D 印刷は動画に無い", source)
        self.assertIn("外部ラベル", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.negative_poisson import rich_markdown, template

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
        from scripts.negative_poisson import rich_markdown

        text = rich_markdown(observations(), toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertNotIn(".gif", text)
        self.assertIn("spatial", text)
        self.assertIn("card-board", text)
        self.assertIn("compare", text)
        self.assertIn("frames", text)
        self.assertIn("bento", text)


if __name__ == "__main__":
    unittest.main()
