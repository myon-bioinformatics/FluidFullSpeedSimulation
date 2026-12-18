"""Publish still-projection docs for geared five-bar poses."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.geared_five_bar_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.geared_five_bar_sim import simulate_geared_five_bar

DOC = Path(__file__).resolve().parents[1] / "docs/geared-five-bar.md"
RICH = DOC.with_name("geared-five-bar-rich.md")


def observations():
    return simulate_geared_five_bar()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", lesson_records()),
        ("つくりかた", stages_board()),
        ("数値コマ", numeric_frames(result)),
        ("比較", compare(result)),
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
    return f"""# 歯車五節リンクの離散姿勢（静止投影）

等歯車 1:1 の五節機構で、歯ずれ位相ごとのペン軌跡幅を受け入れる。
閉形式は SciSeqInfSuites、位相代数は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| max\\|x\\|（0歯） | {result['max_abs_x_line_m']:.6e} m |
| max\\|x\\|（N/2） | {result['max_abs_x_eight_m']:.6e} m |
| 直線の方が細い | {result['line_narrower']} |

[計算コード](../fluidlib/geared_five_bar_sim.py)

## 再現手順

[GIF不要の原稿](geared-five-bar-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.geared_five_bar --rich-markdown > docs/geared-five-bar-rich.md
python -m scripts.geared_five_bar
python -m unittest discover -s tests -p 'test_geared_five_bar.py'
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
