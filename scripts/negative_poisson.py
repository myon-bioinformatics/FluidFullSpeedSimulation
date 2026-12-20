"""Publish still-projection docs for negative-Poisson lattice compression (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.negative_poisson_guide import (
    LESSON_STEPS,
    paper_label_bento,
    poisson_lesson_records,
    poisson_stages_board,
    poisson_table_frames,
    widen_vs_thin_compare,
)
from fluidlib.negative_poisson_sim import simulate_negative_poisson, width_spatial_record

DOC = Path(__file__).resolve().parents[1] / "docs/negative-poisson.md"
RICH = DOC.with_name("negative-poisson-rich.md")


def observations():
    return simulate_negative_poisson()


def table_rows(res: dict) -> list[str]:
    rows = [
        f"| 広がる格子の印刷比 | {res['widen_ratio']:.12g} |",
        f"| ほぼ不変の印刷比 | {res['barely_ratio']:.12g} |",
        f"| 細る格子の印刷比 | {res['thin_ratio']:.12g} |",
        f"| 広がる格子の工学 ν | {res['widen_engineering']:.12g} |",
        f"| ほぼ不変の工学 ν | {res['barely_engineering']:.12g} |",
        f"| 細る格子の工学 ν | {res['thin_engineering']:.12g} |",
        f"| 広がるを受け入れ | {str(res['widen_accepted']).lower()} |",
        f"| ほぼ不変を受け入れ | {str(res['barely_accepted']).lower()} |",
        f"| 細るを受け入れ | {str(res['thin_accepted']).lower()} |",
        f"| 同じ圧縮ひずみ | {str(res['equal_strain']).lower()} |",
        f"| 論文値 −2.711 | {res['paper_poisson_a']:.12g} |",
        f"| 論文値 −1.897 | {res['paper_poisson_b']:.12g} |",
        f"| 論文データ数 | {res['paper_dataset_size']:,} |",
        f"| 論文値は模型結果か | {str(res['paper_values_are_model_results']).lower()} |",
        f"| 探索を再実行したか | {str(res['search_rerun']).lower()} |",
        f"| 動画に 3D 印刷があるか | {str(res['printing_in_video']).lower()} |",
    ]
    return rows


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
        ("幅の標本", [{"spatial": width_spatial_record(res)}]),
        ("五枚のカード", poisson_stages_board()),
        ("手送りレッスン", poisson_lesson_records()),
        ("同一時刻の表", poisson_lesson_records(guide=False, tabs=True)),
        ("静止表", poisson_table_frames(res)),
        ("広がると細る", widen_vs_thin_compare(res)),
        ("論文ラベル bento", paper_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "五枚は番号付き `card-board` と手送り `guide`、幅の標本は `spatial`、"
        "静止表は `state_frames`、広がると細るは `compare`、同一時刻は `tabs`、"
        "論文ラベルは `bento` で残す。変形の再生や GIF 系列は書かない。theme: auto は Pages 側。\n"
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
    return f"""# 負のポアソン比の離散圧縮（静止投影）

短い動画 [負のポアソン比](https://x.com/gijutsu_himitsu/status/2134481749577249249)
から、**静止で検査できる主張だけ**を取る。三つの格子を同じだけ押し、一つは横に広がり、
一つはほとんど変わらず、一つは細る。印刷するポアソン比は横の変化を縦の変化で割った値。
論文の −2.711 と −1.897、データ数 965,736 は外部ラベルであり、この模型の結果ではない。
965,736 件の探索は再実行しない。キャプションの 3D 印刷は動画に無い。
アニメーションエンジンや中割は置かない。

## 数値受け入れ

標識した 2D 模型格子を同じ圧縮ひずみで離散に押す。菱形は広がり、正方格子は幅がほぼ変わらず、
回転する正方形は細る。これは離散の模型受入であり、論文探索の再現ではない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 広がる格子の印刷比 | 0 |
<!-- /errors -->

差は離散標本の丸めである。論文値は外部ラベルとして残す。

## 計算条件

- 菱形: 辺 1、静止高さ 1.2
- 正方格子: 幅 1.6、高さ 1.2
- 回転正方形: 辺 1、静止角 25°
- 圧縮ひずみ 0.10、分割 4
- 観測は既存格子点のみ

### 五枚

{steps}

[計算コード](../fluidlib/negative_poisson_sim.py)

## 再現手順

[GIF不要の原稿](negative-poisson-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.negative_poisson --rich-markdown > docs/negative-poisson-rich.md
python -m scripts.negative_poisson
python -m unittest discover -s tests -p 'test_negative_poisson.py'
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
