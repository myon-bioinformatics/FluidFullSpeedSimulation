"""Discrete LIF acceptance and still-projection checks."""

import json, unittest

from fluidlib.lif_neuron_guide import lif_sample_frames, neuron_lesson_frames
from fluidlib.lif_neuron_sim import simulate_lif_neuron
from scripts.lif_neuron import DOC


class LifNeuronSimTests(unittest.TestCase):
    def test_spikes_with_supraliminal_drive(self) -> None:
        result = simulate_lif_neuron(
            duration_s=0.1,
            steps=1000,
            current_a=5.0e-9,
            sample_count=4,
        )
        self.assertGreater(result["spike_count"], 0)
        self.assertGreater(result["v_inf_v"], result["samples"][0]["voltage_v"])
        self.assertEqual(len(result["samples"]), 4)

    def test_rejects_bad_threshold(self) -> None:
        with self.assertRaises(ValueError):
            simulate_lif_neuron(v_thresh_v=-0.08, v_rest_v=-0.07)


class LifNeuronDocsTests(unittest.TestCase):
    def test_lesson_and_samples(self) -> None:
        lesson = neuron_lesson_frames()
        self.assertEqual(list(lesson[0]), ["frames"])
        self.assertEqual(len(lesson[0]["frames"]["frames"]), 4)
        frames = lif_sample_frames()
        self.assertEqual(len(frames[0]["frames"]["frames"]), 2)

    def test_published_markdown(self) -> None:
        source = DOC.read_text(encoding="utf-8")
        self.assertIn("漏れ積分発火", source)
        self.assertIn("## 静止投影", source)
        self.assertIn("## 再現手順", source)
        self.assertIn("```toon", source)
        self.assertNotIn("gif-series", source)

    def test_canonical_export_keeps_reproduction_and_records(self) -> None:
        from scripts.lif_neuron import rich_markdown, template

        text = rich_markdown(toon=json)
        base, reproduction = template().split("## 再現手順", 1)
        self.assertTrue(text.startswith(base.rstrip() + "\n"))
        self.assertTrue(text.endswith("## 再現手順" + reproduction))
        self.assertIn("```toon\n", text)
        self.assertNotIn("-rich.md", text)

    def test_rich_export(self) -> None:
        try:
            import toon_format as toon
        except ModuleNotFoundError as error:
            if error.name != "toon_format":
                raise
            self.skipTest("Portfolio TOON required for export verification")
        from scripts.lif_neuron import rich_markdown

        text = rich_markdown(toon=toon)
        self.assertEqual(text, DOC.read_text(encoding="utf-8"))
        self.assertIn("frames", text)


if __name__ == "__main__":
    unittest.main()
