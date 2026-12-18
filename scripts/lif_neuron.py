"""Publish still-projection docs for discrete LIF neuron acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.lif_neuron_guide import lif_sample_frames, neuron_lesson_frames
from fluidlib.lif_neuron_sim import simulate_lif_neuron

DOC = Path(__file__).resolve().parents[1] / "docs/lif-neuron.md"
RICH = DOC.with_name("lif-neuron-rich.md")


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

    parts = [
        DOC.read_text(encoding="utf-8").split("## 再現手順", 1)[0].rstrip() + "\n",
        "## 静止投影（アニメーションなし）\n",
    ]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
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

[GIF不要の原稿](lif-neuron-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lif_neuron --rich-markdown > docs/lif-neuron-rich.md
python -m scripts.lif_neuron
python -m unittest discover -s tests -p 'test_lif_neuron.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true")
    mode.add_argument("--init", action="store_true")
    args = parser.parse_args()
    if args.init or not DOC.exists():
        DOC.write_text(template(), encoding="utf-8")
    if args.rich_markdown:
        import toon_format as toon

        if not DOC.exists():
            DOC.write_text(template(), encoding="utf-8")
        print(rich_markdown(toon=toon), end="")
        raise SystemExit(0)
    DOC.write_text(template(), encoding="utf-8")
