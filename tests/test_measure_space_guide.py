"""Still measure-space lesson: outer measure is evaluated from above."""
import unittest

from fluidlib.measure_space_guide import (
    MEASURE_SPACE_STEPS,
    OUTER_MEASURE_STEP,
    measure_space_guide_records,
    outer_measure_lines,
)
from fluidlib.timeline import lesson_frames_records
from scripts.measure_space_guide import DOC, markdown


class LessonFramesTests(unittest.TestCase):
    def test_lesson_frames_are_hand_stepped_text(self):
        records = lesson_frames_records(
            {"甲": ("一文",), "乙": ("二文", "三文")}, title="例題")
        panel = records[0]["frames"]
        self.assertEqual(panel["guide"], True)
        self.assertEqual([f["label"] for f in panel["frames"]], ["甲", "乙"])
        self.assertEqual(
            panel["frames"][1]["checklist"]["sections"][0]["items"],
            [{"label": "二文", "state": "info"}, {"label": "三文", "state": "info"}])
        tabs = lesson_frames_records(
            {"甲": "一文", "乙": ("二文",)}, title="例題", tabs=True, guide=False)
        self.assertEqual(tabs[0]["frames"]["tabs"], True)
        for bad in (
            {},
            {"甲": ("一文",)},
            {"甲": (), "乙": ("二文",)},
            {"甲": ("",), "乙": ("二文",)},
            {" ": ("一文",), "乙": ("二文",)},
        ):
            with self.assertRaises(ValueError):
                lesson_frames_records(bad, title="例題")


class MeasureSpaceGuideTests(unittest.TestCase):
    def test_outer_measure_is_from_above(self):
        lines = outer_measure_lines()
        joined = "\n".join(lines)
        self.assertIn("上から", joined)
        self.assertNotIn("下から", joined)
        self.assertTrue(any("inf" in line or "⊆" in line for line in lines))

    def test_guide_records_keep_eight_steps_and_outer_copy(self):
        self.assertEqual(len(MEASURE_SPACE_STEPS), 8)
        records = measure_space_guide_records()
        panel = records[0]["frames"]
        self.assertEqual(panel["title"], "測度空間をつくる")
        self.assertEqual(panel["guide"], True)
        labels = [f["label"] for f in panel["frames"]]
        self.assertEqual(labels, list(MEASURE_SPACE_STEPS))
        outer = next(f for f in panel["frames"] if f["label"] == OUTER_MEASURE_STEP)
        items = [item["label"] for item in outer["checklist"]["sections"][0]["items"]]
        self.assertEqual(items, list(outer_measure_lines()))
        self.assertTrue(any("上から" in item for item in items))
        self.assertFalse(any("下から" in item for item in items))

    def test_published_markdown_matches_generator(self):
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(source, markdown(toon=__import__("json")))
        self.assertIn("上から", source)
        self.assertIn("外測度は上から", source)
        self.assertNotIn("下から評価", source)
        self.assertIn(OUTER_MEASURE_STEP, source)


if __name__ == "__main__":
    unittest.main()
