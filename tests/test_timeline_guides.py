import unittest
from importlib.util import find_spec

from scripts.timeline_guides import DOC, observations, report, sections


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

    @unittest.skipUnless(find_spec("toon_format") and find_spec("draglib"), "publication checkouts")
    def test_published_figures(self):
        import toon_format
        from draglib.gif import chain_gif_bytes, series_gif_bytes

        chain, cases = observations()
        blocks, chart = sections(chain, cases)
        source = DOC.read_text(encoding="utf-8")
        for part, (_, record) in zip(source.split("```toon\n")[1:], blocks.values(), strict=True):
            self.assertEqual(toon_format.loads(part.split("```")[0]), record)
        self.assertEqual(DOC.with_name("chain-return.gif").read_bytes(),
                         chain_gif_bytes(chain, delay_cs=18))
        self.assertEqual(DOC.with_name("cell-transfer.gif").read_bytes(),
                         series_gif_bytes(chart["series"], frames=20, delay_cs=18))
