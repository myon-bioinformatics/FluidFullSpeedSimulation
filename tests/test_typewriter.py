"""Acceptance and still-projection checks for the typewriter feed."""

from __future__ import annotations

import unittest

from fluidlib.typewriter_guide import compare, lesson_records, numeric_frames
from fluidlib.typewriter_sim import type_text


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

    def test_still_projection_builds(self) -> None:
        result = type_text()
        self.assertTrue(lesson_records())
        self.assertTrue(numeric_frames(result))
        self.assertTrue(compare(result))


if __name__ == "__main__":
    unittest.main()
