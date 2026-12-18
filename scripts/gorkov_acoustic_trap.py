"""Publish still-projection docs for Gor'kov acoustic-trap acceptance."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.gorkov_acoustic_trap_guide import (
    trap_compare,
    trap_lesson_records,
    trap_numeric_frames,
    trap_stages_board,
)
from fluidlib.gorkov_acoustic_trap_sim import simulate_gorkov_trap_axis

DOC = Path(__file__).resolve().parents[1] / "docs/gorkov-acoustic-trap.md"
RICH = DOC.with_name("gorkov-acoustic-trap-rich.md")


def observations():
    return simulate_gorkov_trap_axis()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", trap_lesson_records()),
        ("つくりかた", trap_stages_board()),
        ("数値コマ", trap_numeric_frames(result)),
        ("比較", trap_compare(result)),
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
    return f"""# 音響トラクタービームの離散受入（静止投影）

定在超音波の Gor'kov ポテンシャルを軸上で標本し、圧力ノード罠が極小で復元力を持つことを受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 波長 λ | {result['wavelength_m']:.6e} m |
| 罠 z/λ | {result['trap_z_m'] / result['wavelength_m']:.6f} |
| 罠での \\|F\\| | {result['trap_force_abs_n']:.6e} N |
| 復元積 | {result['restoring_product']:.6e} |
| 曲率 | {result['curvature_at_trap']:.6e} |

[計算コード](../fluidlib/gorkov_acoustic_trap_sim.py)

## 再現手順

[GIF不要の原稿](gorkov-acoustic-trap-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gorkov_acoustic_trap --rich-markdown > docs/gorkov-acoustic-trap-rich.md
python -m scripts.gorkov_acoustic_trap
python -m unittest discover -s tests -p 'test_gorkov_acoustic_trap.py'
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
