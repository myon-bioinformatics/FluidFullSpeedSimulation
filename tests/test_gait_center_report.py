"""Check the published gait tables without loading an image library."""
import json
import unittest

from scripts.gait_center import DOC, cycles, report


class GaitReportTests(unittest.TestCase):
    def test_published_frames_and_markdown(self):
        source = DOC.read_text(encoding="utf-8")
        data = cycles()
        self.assertEqual(report(source, data), source)
        self.assertIn("](gait-center.gif)", source)
        self.assertEqual(DOC.with_suffix(".gif").read_bytes()[:6], b"GIF89a")
        for name, frames in data.items():
            self.assertEqual([f["phase"] for f in frames], [i / 40 for i in range(41)])
            x, y = frames[20]["center_from_stance"]
            self.assertIn(f"| {name} | {x:+.3f} | {y:.3f} |", source)
        self.assertNotEqual(report(source.replace("+0.215", "+9.999"), data),
                            source.replace("+0.215", "+9.999"))

    def test_phase_observations(self):
        from scripts.gait_center import charts

        data = cycles()
        views = list(charts(data))
        self.assertEqual(len(views), 2)
        for axis, view in enumerate(views):
            for series, name in zip(view["series"], data, strict=True):
                self.assertEqual(series["name"], name)
                self.assertEqual(series["mode"], "markers")
                self.assertEqual(series["x"], [i / 40 for i in range(41)])
                self.assertEqual(series["y"], [f["center_from_stance"][axis] for f in data[name]])

    def test_canonical_export_keeps_reproduction_and_records(self):
        from scripts.gait_center import rich_markdown

        source = DOC.read_text(encoding="utf-8")
        text = rich_markdown(source, cycles(), toon=json)
        self.assertIn("](gait-center.gif)", text)
        self.assertIn("## 再現手順", text)
        self.assertNotIn("-rich.md", text)
        self.assertEqual(text.count("```toon\n"), 2)
        self.assertIn("<!-- plots -->", text)
        self.assertIn("<!-- /plots -->", text)

    def test_rich_export(self):
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.gait_center import charts, rich_markdown

        data = cycles()
        text = rich_markdown(DOC.read_text(encoding="utf-8"), data, toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("](gait-center.gif)", text)
        self.assertIn("## 再現手順", text)
        self.assertNotIn("-rich.md", text)
        blocks = text.split("```toon\n")[1:]
        for block, view in zip(blocks, charts(data), strict=True):
            self.assertEqual(toon.loads(block.split("\n```")[0]), {"multi-series": view})
