"""Publish still-projection docs for four classical mechanisms (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.classical_mechanisms_guide import (
    MECHANISM_CARDS,
    mechanism_phase_frames,
    mechanisms_board,
    mechanisms_layout_compare,
)
from fluidlib.classical_mechanisms_sim import simulate_classical_mechanisms

DOC = Path(__file__).resolve().parents[1] / "docs/classical-mechanisms.md"
RICH = DOC.with_name("classical-mechanisms-rich.md")


def observations():
    return simulate_classical_mechanisms()


def rich_markdown(*, toon) -> str:
    poses = observations()
    blocks = [
        ("四枚ポスター", mechanisms_board()),
        ("格子と縦並び", mechanisms_layout_compare()),
        ("端点コマ", mechanism_phase_frames(poses)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [
        DOC.read_text(encoding="utf-8").split("## 再現手順", 1)[0].rstrip() + "\n",
        "## 静止投影（アニメーションなし）\n",
        "四機構は番号付き `card-board`、格子／縦並びは `card_board_layout_compare_records`、"
        "端点は手送り `guide` の `state_frames` で残す。同期ハイライトや中割りは書かない。\n",
    ]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    cards = "\n".join(
        f"- **{card['title']}** (`{card['id']}`): {card['lines'][0]} — {card['lines'][2]['text']}"
        for card in MECHANISM_CARDS
    )
    poses = observations()
    gov_in = poses["governor"]["内寄せ"]
    gov_out = poses["governor"]["外開き"]
    return f"""# 古典機構の四枚（静止投影）

交叉臂の調速器、扇形歯車とラック、踏板クランク、差動秤の四機構を、
同期ループのギャラリーではなく静止カードと端点コマで残す。

## 機構一覧

{cards}

## 端点の受け入れ（例: 調速器）

| 状態 | θ / rad | スリーブ高さ / m | ボール半径 / m |
|:---|---:|---:|---:|
| 内寄せ | {gov_in['theta_rad']:.4f} | {gov_in['sleeve_height_m']:.4f} | {gov_in['ball_radius_m']:.4f} |
| 外開き | {gov_out['theta_rad']:.4f} | {gov_out['sleeve_height_m']:.4f} | {gov_out['ball_radius_m']:.4f} |

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/classical_mechanisms_sim.py)

## 再現手順

[GIF不要の原稿](classical-mechanisms-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.classical_mechanisms --rich-markdown > docs/classical-mechanisms-rich.md
python -m scripts.classical_mechanisms
python -m unittest discover -s tests -p 'test_classical_mechanisms.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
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
