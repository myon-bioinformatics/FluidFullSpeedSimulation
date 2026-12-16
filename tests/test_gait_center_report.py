"""Check the published gait tables without loading an image library."""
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
