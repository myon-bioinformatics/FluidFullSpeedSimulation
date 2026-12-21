"""Publish still-projection docs for Lagrangian disk-in-bowl acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.lagrangian_disk_bowl_guide import (
    disk_lesson_records,
    disk_numeric_frames,
    disk_stages_board,
)
from fluidlib.lagrangian_disk_bowl_sim import simulate_lagrangian_disk_bowl

DOC = Path(__file__).resolve().parents[1] / "docs/lagrangian-disk-bowl.md"


def observations():
    return simulate_lagrangian_disk_bowl(sample_count=5)


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", disk_lesson_records()),
        ("つくりかた", disk_stages_board()),
        ("数値コマ", disk_numeric_frames(result)),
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
    return f"""# ばね鉢・円盤ラグランジュの離散受入（静止投影）

L = T − V の 2 自由度を RK4 で積分し、エネルギー保存と小振動モーダルを受け入れる。
閉形式は SciSeqInfSuites、作用の停留は Aoi。周波数は微小振幅の線形解析参照で、非線形軌道から計測した値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| max \\|ΔE\\| | {result['max_energy_error_j']:.6e} J |
| 線形解析参照 ω_x | {result['omega_x_rad_s']:.6f} rad/s |
| 線形解析参照 ω_φ | {result['omega_phi_rad_s']:.6f} rad/s |
| モーダル \\|Δx\\| | {result['modal_x_error']:.6e} m |
| モーダル \\|Δφ\\| | {result['modal_phi_error']:.6e} rad |

[計算コード](../fluidlib/lagrangian_disk_bowl_sim.py)

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lagrangian_disk_bowl
python -m unittest discover -s tests -p 'test_lagrangian_disk_bowl.py'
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
