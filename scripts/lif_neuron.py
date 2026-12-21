"""Publish still-projection docs for discrete LIF neuron acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.lif_neuron_guide import lif_sample_frames, neuron_lesson_frames
from fluidlib.lif_neuron_sim import simulate_lif_neuron

DOC = Path(__file__).resolve().parents[1] / "docs/lif-neuron.md"


def observations():
    return simulate_lif_neuron()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", neuron_lesson_frames()),
        ("端点コマ", lif_sample_frames(result)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    base, reproduction = template(result).split("## 再現手順", 1)
    parts = [
        base.rstrip() + "\n",
        "## 静止投影（アニメーションなし）\n",
    ]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n\n## 再現手順" + reproduction


def template(result=None) -> str:
    if result is None:
        result = observations()
    return f"""# 漏れ積分発火の離散受入（静止投影）

生体ニューロンの LIF を前進オイラーで離散化し、発火回数と膜電位標本を受け入れる。
シグモイド恒等式は Aoi、膜電位の閉形式は SciSeqInfSuites。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 終了スパイク数 | {result['spike_count']} |
| V_∞ = V_r + R I | {result['v_inf_v']:.6e} V |
| 最終 V | {result['final_voltage_v']:.6e} V |

[計算コード](../fluidlib/lif_neuron_sim.py)

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lif_neuron
python -m unittest discover -s tests -p 'test_lif_neuron.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rich-markdown", action="store_true",
                        help="Write the canonical Markdown+TOON to stdout instead of the document")
    args = parser.parse_args()
    import toon_format as toon

    document = rich_markdown(toon=toon)
    if args.rich_markdown:
        print(document, end="")
    else:
        DOC.write_text(document, encoding="utf-8")
