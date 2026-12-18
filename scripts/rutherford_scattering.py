"""Publish still-projection docs for Rutherford scattering acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.rutherford_scattering_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.rutherford_scattering_sim import simulate_rutherford_scatter

DOC = Path(__file__).resolve().parents[1] / "docs/rutherford-scattering.md"
RICH = DOC.with_name("rutherford-scattering-rich.md")


def observations():
    return simulate_rutherford_scatter()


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
    return f"""# Rutherford 金箔散乱の離散受入（静止投影）

衝突径数格子から散乱角を求め、1/sin⁴(θ/2) の前方優勢を受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 前方比 | {result['forward_ratio']:.6e} |
| 直進数 | {result['straight_count']} |
| 後方数 | {result['bounced_count']} |
| 前方優勢 | {result['forward_dominant']} |

[計算コード](../fluidlib/rutherford_scattering_sim.py)

## 再現手順

[GIF不要の原稿](rutherford-scattering-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rutherford_scattering --rich-markdown > docs/rutherford-scattering-rich.md
python -m scripts.rutherford_scattering
python -m unittest discover -s tests -p 'test_rutherford_scattering.py'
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
