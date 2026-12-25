import json
import unittest
from importlib.machinery import PathFinder
from importlib.util import find_spec

from scripts.timeline_guides import DOC, observations, report, rich_markdown, sections


class TimelineGuideTests(unittest.TestCase):
    def test_stop_and_return(self):
        chain, _ = observations()
        self.assertEqual([f["step"] for f in chain], list(range(23)))
        nodes = [f["nodes"] for f in chain]
        self.assertEqual(nodes[10:13], [nodes[10]] * 3)
        self.assertEqual(nodes[9][0], nodes[13][0])
        self.assertLess(nodes[13][-1][1], nodes[9][-1][1])
        self.assertEqual(nodes[0][0], nodes[-1][0])
        self.assertNotEqual(nodes[0][-1], nodes[-1][-1])

    def test_charge_and_published_tables(self):
        blocks, chart = sections(*observations())
        self.assertEqual([s["y"] for s in chart["series"]],
                         [[0] * 21, [0] + [2] * 20, list(range(0, 81, 4))])
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, blocks), source)
        corrupt = source.replace("| 20 | 0 | 2 | 80 |", "| 20 | 0 | 2 | 81 |")
        self.assertNotEqual(source, corrupt)
        self.assertEqual(report(corrupt, blocks), source)
        for name in ("chain-return.gif", "cell-transfer.gif"):
            self.assertIn(f"]({name})", source)
            self.assertEqual(DOC.with_name(name).read_bytes()[:6], b"GIF89a")
        self.assertIn("<!-- chain-area -->", source)
        self.assertIn("<!-- cell-area -->", source)
        self.assertNotIn("chain-preview", source)
        self.assertNotIn("cell-figure", source)
        self.assertEqual(list(blocks["cell-board"][1][0]), ["bento"])
        self.assertEqual(list(blocks["cell-catalog"][1][0]), ["card-board"])
        catalog = blocks["cell-catalog"][1][0]["card-board"]
        self.assertEqual(catalog["numbered"], True)
        self.assertEqual([card["id"] for card in catalog["cards"]],
                         ["隔膜なし", "不透過膜", "多孔質膜"])
        self.assertEqual(list(blocks["cell-compare"][1][0]), ["compare"])
        self.assertEqual([set(item) for item in blocks["chain"][1]], [{"frames"}])
        self.assertEqual([set(item) for item in blocks["cell"][1]],
                         [{"multi-series"}, {"frames"}])
        self.assertEqual(
            [frame["duration_ms"] for frame in blocks["chain"][1][0]["frames"]["frames"]],
            [180] * 7)
        self.assertEqual(
            [frame["duration_ms"] for frame in blocks["cell"][1][1]["frames"]["frames"]],
            [180] * 5)

    def test_rich_markdown_uses_observed_points_and_keeps_frames_in_order(self):
        chain, cases = observations()
        blocks, chart = sections(chain, cases)
        source = DOC.read_text(encoding="utf-8")
        output = rich_markdown(source, chain, blocks, chart, toon=json)
        self.assertNotIn(".gif)", output)
        self.assertIn("| 20 | 0 | 2 | 80 |", output)
        records = [json.loads(part.split("```")[0]) for part in output.split("```toon\n")[1:]]
        self.assertEqual(len(records), 7)
        spatial = records[0]["spatial"]
        self.assertEqual(spatial["anchors"], {
            "先頭": chain[9]["nodes"][0], "往路の末尾": chain[9]["nodes"][-1],
            "復路の末尾": chain[13]["nodes"][-1],
        })
        for step, element in zip((9, 13), spatial["elements"], strict=True):
            self.assertEqual(element["type"], "polyline")
            self.assertEqual(element["points"], chain[step]["nodes"])
        self.assertEqual(records[1], blocks["chain"][1][0])
        for have, original in zip(records[2]["multi-series"]["series"], chart["series"], strict=True):
            self.assertEqual(have, dict(original, mode="markers"))
        self.assertEqual(records[3], blocks["cell"][1][1])
        self.assertEqual(records[4], blocks["cell-board"][1][0])
        self.assertEqual(records[5], blocks["cell-catalog"][1][0])
        self.assertEqual(records[6], blocks["cell-compare"][1][0])

    @unittest.skipUnless(PathFinder.find_spec("toon_format") and find_spec("dragolib"), "publication checkouts")
    def test_published_figures(self):
        import toon_format
        from dragolib.gif import chain_gif_bytes, series_gif_bytes

        chain, cases = observations()
        blocks, chart = sections(chain, cases)
        source = DOC.read_text(encoding="utf-8")
        expected = [
            *blocks["chain"][1],
            *blocks["cell"][1],
            blocks["cell-board"][1][0],
            blocks["cell-catalog"][1][0],
            blocks["cell-compare"][1][0],
        ]
        for part, record in zip(source.split("```toon\n")[1:], expected, strict=True):
            self.assertEqual(toon_format.loads(part.split("```")[0]), record)
        from dragowing import spatial_figure

        portable = rich_markdown(source, chain, blocks, chart, toon=toon_format)
        args = toon_format.loads(portable.split("```toon\n", 1)[1].split("```", 1)[0])["spatial"]
        spec = spatial_figure(**args)
        self.assertEqual(spec["layout"]["yaxis"]["scaleanchor"], "x")
        self.assertEqual(spec["layout"]["yaxis"]["scaleratio"], 1)
        self.assertEqual(DOC.with_name("chain-return.gif").read_bytes(),
                         chain_gif_bytes(chain, delay_cs=18))
        self.assertEqual(DOC.with_name("cell-transfer.gif").read_bytes(),
                         series_gif_bytes(chart["series"], frames=20, delay_cs=18))
