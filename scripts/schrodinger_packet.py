"""Publish still-projection docs for the free Schrödinger packet (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.schrodinger_packet_guide import (
    LESSON_STEPS,
    packet_label_bento,
    packet_lesson_records,
    packet_stages_board,
    packet_table_frames,
    start_vs_late_compare,
)
from fluidlib.schrodinger_packet_sim import density_spatial_record, simulate_schrodinger_packet

DOC = Path(__file__).resolve().parents[1] / "docs/schrodinger-packet.md"
RICH = DOC.with_name("schrodinger-packet-rich.md")


def observations():
    return simulate_schrodinger_packet()


def table_rows(res: dict) -> list[str]:
    return [
        f"| ħ | {res['hbar']:.12g} |",
        f"| m | {res['mass']:.12g} |",
        f"| 始めの離散ノルム | {res['start']['discrete_norm']:.12g} |",
        f"| 遅い離散ノルム | {res['end']['discrete_norm']:.12g} |",
        f"| 始めの離散幅 | {res['start']['discrete_width']:.12g} |",
        f"| 遅い離散幅 | {res['end']['discrete_width']:.12g} |",
        f"| ノルムが 1 付近か | {str(res['start_norm_near_one'] and res['end_norm_near_one']).lower()} |",
        f"| 幅が増えたか | {str(res['width_grew']).lower()} |",
        f"| 動画ラベル σ 始め | {res['video_sigma_start_label']:.2f} |",
        f"| 動画ラベル σ 終わり | {res['video_sigma_end_label']:.2f} |",
        f"| ラベルを模型に合わせたか | {str(res['sigma_labels_are_fitted_simulation']).lower()} |",
        f"| ポリリズムを入力したか | {str(res['polyrhythm_is_physics_input']).lower()} |",
        f"| Klein-Gordon を流用したか | {str(res['klein_gordon_overloaded']).lower()} |",
        f"| アニメーションしたか | {str(res['animation_played']).lower()} |",
    ]


def report(source: str, res: dict) -> str:
    start, end = "<!-- errors -->", "<!-- /errors -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    header = "| 検査 | 値 |\n|:---|---:|"
    body = "\n".join([header, *table_rows(res)])
    return before + start + "\n" + body + "\n" + end + after


def rich_markdown(source: str, res: dict, *, toon) -> str:
    text = report(source, res).split("## 再現手順", 1)[0].rstrip() + "\n"
    blocks = [
        ("始めの確率密度", [{"spatial": density_spatial_record(res["start"], title="始めの確率密度")}]),
        ("遅い確率密度", [{"spatial": density_spatial_record(res["end"], title="遅い確率密度")}]),
        ("四枚のカード", packet_stages_board()),
        ("手送りレッスン", packet_lesson_records()),
        ("同一時刻の表", packet_lesson_records(guide=False, tabs=True)),
        ("静止表", packet_table_frames(res)),
        ("始めと遅い時刻", start_vs_late_compare(res)),
        ("ノルム bento", packet_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、確率密度は `spatial`、"
        "静止表は `state_frames`、始めと遅いは `compare`、同一時刻は `tabs`、"
        "ノルムは `bento` で残す。波束の再生も音声も書かない。theme: auto は Pages 側。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in LESSON_STEPS.items()
    )
    return f"""# 自由 Schrödinger 波束（静止投影）

動画 [Schrödinger's Equation](https://x.com/anish2good/status/2134203152065081700)
から、**静止で検査できる主張だけ**を取る。ħ=m=1。印刷の幅は
σ(t)=σ0 √(1+(t/(2 σ0²))²)。開始ラベルは 0.80、遅いコマは 1.38。x は -10.5 から 10.5。
離散標本でノルムが 1 付近に留まり、幅が増えることを受け入れる。ラベルは模型出力ではない。
Klein-Gordon 波束は使わない。3:2 ポリリズムはシミュレーション入力ではない。
閉形式の正本は SSIS `schrodinger_free_packet_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| ħ | 0 |
<!-- /errors -->

差は有限窓の台形則の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- ħ = m = 1、σ0 は開始ラベル 0.80
- x ∈ [-10.5, 10.5]、211 点
- 遅い時刻 t = 2.4（ラベル 1.38 に合わせない）
- 観測は既存格子点のみ

### 四枚

{steps}

[計算コード](../fluidlib/schrodinger_packet_sim.py)

## 再現手順

[GIF不要の原稿](schrodinger-packet-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.schrodinger_packet --rich-markdown > docs/schrodinger-packet-rich.md
python -m scripts.schrodinger_packet
python -m unittest discover -s tests -p 'test_schrodinger_packet.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
    args = parser.parse_args()
    res = observations()
    if args.init or not DOC.exists():
        DOC.write_text(report(template(), res), encoding="utf-8")
    if args.rich_markdown:
        import toon_format as toon

        print(rich_markdown(DOC.read_text(encoding="utf-8"), res, toon=toon), end="")
        raise SystemExit(0)
    DOC.write_text(report(DOC.read_text(encoding="utf-8"), res), encoding="utf-8")
