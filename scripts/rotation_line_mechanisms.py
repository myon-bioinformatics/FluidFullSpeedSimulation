"""Publish still-projection docs for rotation→line mechanisms (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.rotation_line_mechanisms_guide import (
    MECHANISM_CARDS,
    mechanism_phase_frames,
    mechanisms_board,
    mechanisms_layout_compare,
)
from fluidlib.rotation_line_mechanisms_sim import (
    cardan_diameter_error,
    simulate_rotation_line_mechanisms,
)

DOC = Path(__file__).resolve().parents[1] / "docs/rotation-line-mechanisms.md"
RICH = DOC.with_name("rotation-line-mechanisms-rich.md")


def observations():
    return simulate_rotation_line_mechanisms()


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
    cardan_err = cardan_diameter_error()
    left = poses["cardan"]["左端"]
    right = poses["cardan"]["右端"]
    return f"""# 回転だけで直線を描く（静止投影）

Oldham・剪叉・Hoeken・Cardan の四機構を、同期ループではなく静止カードと端点コマで残す。
純数学の直径恒等式は Aoi、物理パラメータの閉形式は SciSeqInfSuites。

## 機構一覧

{cards}

## 端点の受け入れ（例: Cardan）

| 状態 | 転がり角 / rad | x / m | 直径ずれ / m |
|:---|---:|---:|---:|
| 左端 | {left['roll_rad']:.4f} | {left['x_m']:.4f} | {left['dev_from_diameter_m']:.3e} |
| 右端 | {right['roll_rad']:.4f} | {right['x_m']:.4f} | {right['dev_from_diameter_m']:.3e} |

円周標本の最大直径ずれ: `{cardan_err:.3e}`（目標 `< 1e-12`）。

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/rotation_line_mechanisms_sim.py)

## 再現手順

[GIF不要の原稿](rotation-line-mechanisms-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotation_line_mechanisms --rich-markdown > docs/rotation-line-mechanisms-rich.md
python -m scripts.rotation_line_mechanisms
python -m unittest discover -s tests -p 'test_rotation_line_mechanisms.py'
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
