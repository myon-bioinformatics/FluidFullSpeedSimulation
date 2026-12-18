"""Publish still-projection docs for Famous Circuits teaching slices."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.famous_circuits_guide import (
    CIRCUIT_CARDS,
    circuit_state_frames,
    circuits_board,
    circuits_lesson_frames,
)
from fluidlib.famous_circuits_sim import simulate_famous_circuit_cases

DOC = Path(__file__).resolve().parents[1] / "docs/famous-circuits.md"
RICH = DOC.with_name("famous-circuits-rich.md")


def observations():
    return simulate_famous_circuit_cases()


def rich_markdown(*, toon) -> str:
    cases = observations()
    blocks = [
        ("四枚ポスター", circuits_board()),
        ("レッスン", circuits_lesson_frames()),
        ("端点コマ", circuit_state_frames(cases)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [
        DOC.read_text(encoding="utf-8").split("## 再現手順", 1)[0].rstrip() + "\n",
        "## 静止投影（アニメーションなし）\n",
        "3D ボードやオシロの再生は書かない。カード・手送りレッスン・端点だけ残す。\n",
    ]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    cards = "\n".join(
        f"- **{card['title']}** (`{card['id']}`): {card['lines'][0]}"
        for card in CIRCUIT_CARDS
    )
    cases = observations()
    bal = cases["wheatstone"]["平衡"]
    unb = cases["wheatstone"]["不平衡"]
    return f"""# Famous Circuits の静止レッスン

[Famous Circuits](https://iamtechartist.com/famous-circuits/) のインタラクティブ 3D を、
番号付きカードと手送りコマに写す。Kirchhoff 代数は Aoi、素子の閉形式は SciSeqInfSuites、
ここはブリッジ電流と整流の離散受入だけ。

## 回路一覧（最初の四系統）

{cards}

## Wheatstone 受け入れ

| 状態 | V_bridge / V | I_total / A | 比誤差 |
|:---|---:|---:|---:|
| 平衡 | {bal['v_bridge_v']:.3e} | {bal['i_total_a']:.6f} | {bal['balance_ratio_error']:.3e} |
| 不平衡 | {unb['v_bridge_v']:.6f} | {unb['i_total_a']:.6f} | {unb['balance_ratio_error']:.6f} |

[計算コード](../fluidlib/famous_circuits_sim.py)

## 再現手順

[GIF不要の原稿](famous-circuits-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.famous_circuits --rich-markdown > docs/famous-circuits-rich.md
python -m scripts.famous_circuits
python -m unittest discover -s tests -p 'test_famous_circuits.py'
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
