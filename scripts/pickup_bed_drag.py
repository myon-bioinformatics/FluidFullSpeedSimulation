"""Publish still-projection docs for pickup-bed tailgate drag acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.pickup_bed_drag_guide import (
    bed_compare,
    bed_lesson_records,
    bed_numeric_frames,
    bed_stages_board,
)
from fluidlib.pickup_bed_drag_sim import simulate_pickup_bed_drag

DOC = Path(__file__).resolve().parents[1] / "docs/pickup-bed-drag.md"
RICH = DOC.with_name("pickup-bed-drag-rich.md")


def observations():
    return simulate_pickup_bed_drag()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", bed_lesson_records()),
        ("つくりかた", bed_stages_board()),
        ("数値コマ", bed_numeric_frames(result)),
        ("比較", bed_compare(result)),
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
    return f"""# テールゲート後流抗力の離散受入（静止投影）

荷台ゲート上げ/下げの粗い後流欠損を格子上で積分し、相対 ΔCd が正であることと SSIS の 2D/3D 帯を受け入れる。
格子結果は符号の受入用で、SciSeqInfSuites の 2D 閉形式や有限幅補正 3D と数値的に同等だとは扱わない。いずれも実車測定値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| Cd（上げ） | {result['cd_up']:.6f} |
| Cd（下げ） | {result['cd_down']:.6f} |
| 格子の相対 ΔCd（符号確認） | {result['relative_delta_cd']:.6f} |
| SSIS 2D 閉形式の相対 ΔCd | {result['closed_relative_delta_2d']:.6f} |
| SSIS 有限幅補正 3D の相対 ΔCd | {result['closed_relative_delta_3d']:.6f} |

[計算コード](../fluidlib/pickup_bed_drag_sim.py)

## 再現手順

[GIF不要の原稿](pickup-bed-drag-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.pickup_bed_drag --rich-markdown > docs/pickup-bed-drag-rich.md
python -m scripts.pickup_bed_drag
python -m unittest discover -s tests -p 'test_pickup_bed_drag.py'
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
