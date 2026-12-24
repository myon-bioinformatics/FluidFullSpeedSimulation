"""Acceptance and still-projection checks for the typewriter feed."""

from __future__ import annotations

import copy
import unittest

from fluidlib.typewriter_guide import compare, lesson_records, numeric_frames, numeric_timeline
from fluidlib.typewriter_sim import type_text, validate_typewriter_result


class TypewriterSimTests(unittest.TestCase):
    def test_default_text_conserves_tiles_and_advances(self) -> None:
        result = type_text()
        self.assertEqual(result["schema"], "typewriter-feed/v1")
        self.assertEqual(result["text"], "TEAM")
        self.assertTrue(result["conservation_ok"])
        self.assertTrue(result["advance_ok"])
        self.assertEqual(result["magazine"] + result["seated"], 8)
        self.assertEqual(result["column"], 4)
        self.assertEqual("".join(result["board"][:4]), "TEAM")
        self.assertEqual(type_text(), result)
        self.assertTrue(all(frame["turned"] for frame in result["frames"][1:]))

    def test_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            type_text("")
        with self.assertRaises(ValueError):
            type_text("A B")
        with self.assertRaises(ValueError):
            type_text("TEAM", columns=3)
        with self.assertRaises(ValueError):
            type_text("TEAM", magazine=2)

    def test_every_state_reaches_the_existing_views(self) -> None:
        for text in ("A", "TEAM", "ABCDEFG", "ABCDEFGH", "ABCDEFGHIJKLMNO", "A" * 16, "文字タイル", "A" * 65):
            with self.subTest(text=text):
                stock = len(text) + 3
                result = type_text(text, columns=len(text), magazine=stock)
                groups = numeric_frames(result)
                panels = [panel for group in groups for panel in group["frames"]["frames"]]
                self.assertTrue(all(2 <= len(g["frames"]["frames"]) <= 8 for g in groups))
                self.assertEqual(len(panels), len(text) + 1)
                self.assertEqual([p["label"] for p in panels],
                                 ["開始", *[f"{i}文字目：{c}" for i, c in enumerate(text, 1)]])
                expected = [[f"残り  {stock - i}", f"装着  {i}", f"列  {i}"]
                            for i in range(len(text) + 1)]
                self.assertEqual([[row["label"] for row in p["checklist"]["sections"][0]["items"]]
                                  for p in panels], expected)
                timeline = numeric_timeline(result)
                series = timeline[0]["multi-series"]["series"]
                xs = list(range(len(text) + 1))
                self.assertEqual([s["x"] for s in series], [xs] * 3)
                self.assertEqual([s["mode"] for s in series], ["markers"] * 3)
                self.assertEqual([s["y"] for s in series], [[stock-i for i in xs], xs, xs])
                self.assertEqual([p["lines"] for group in timeline[1:] for p in group["terminal"]["frames"]], expected)
                self.assertTrue(lesson_records())
                self.assertTrue(compare(result))

    def test_damaged_records_rejected_before_projection(self) -> None:
        original = type_text()
        mutations = (
            lambda r: r["frames"].pop(2),
            lambda r: r["frames"][2].update(magazine=77),
            lambda r: r["frames"][2].update(column=1),
            lambda r: r["frames"][2].update(turned=False),
            lambda r: r["frames"][2].update(letter="X"),
            lambda r: r["frames"][2].update(seated=2.0),
            lambda r: r["frames"][1].update(typed=True),
            lambda r: r["frames"].reverse(),
            lambda r: r["board"].__setitem__(0, "X"),
            lambda r: r.update(conservation_ok=False),
            lambda r: r.update(advance_ok=False),
            lambda r: r.update(schema="typewriter-feed/v2"),
            lambda r: r.update(magazine_start=float("nan")),
        )
        for index, mutate in enumerate(mutations):
            broken = copy.deepcopy(original)
            mutate(broken)
            for project in (validate_typewriter_result, numeric_frames, numeric_timeline, compare):
                with self.subTest(mutation=index, project=project.__name__):
                    with self.assertRaises(ValueError):
                        project(broken)
        self.assertEqual(type_text(), original)


if __name__ == "__main__":
    unittest.main()
