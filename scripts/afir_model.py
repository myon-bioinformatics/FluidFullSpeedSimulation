"""Publish still-projection docs for AFIR-style model descent (no DFT, no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.afir_model_guide import (
    LESSON_STEPS,
    afir_label_bento,
    afir_lesson_records,
    afir_stages_board,
    afir_table_frames,
    tilted_vs_unbiased_compare,
)
from fluidlib.afir_model_sim import (
    simulate_afir_model,
    tilted_spatial_record,
    unbiased_spatial_record,
)

DOC = Path(__file__).resolve().parents[1] / "docs/afir-model.md"
RICH = DOC.with_name("afir-model-rich.md")


def observations():
    return simulate_afir_model()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 臨界バイアス α | {res['critical_linear_bias']:.12g} |",
        f"| 強い力で越えたか | {str(res['strong_crossed']).lower()} |",
        f"| 弱い力で戻ったか | {str(res['weak_returned']).lower()} |",
        f"| 模型障壁 B | {res['model_barrier']:.12g} |",
        f"| 走査上の無バイアス障壁 | {res['unbiased_barrier_on_scan']:.12g} |",
        f"| 動画ラベル 0/96 | {res['video_one_water_trials']} |",
        f"| 動画ラベル 67/96 | {res['video_two_water_trials']} |",
        f"| 動画ラベル 2.1 eV | {res['video_one_water_ev']:.12g} |",
        f"| 動画ラベル 1.2 eV | {res['video_two_water_ev']:.12g} |",
        f"| DFT を走らせたか | {str(res['dft_run']).lower()} |",
        f"| 模型が動画 DFT を再現するか | {str(res['model_reproduces_video_dft']).lower()} |",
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
        ("傾けた障壁", [{"spatial": tilted_spatial_record(res)}]),
        ("外した障壁", [{"spatial": unbiased_spatial_record(res)}]),
        ("四枚のカード", afir_stages_board()),
        ("手送りレッスン", afir_lesson_records()),
        ("同一時刻の表", afir_lesson_records(guide=False, tabs=True)),
        ("静止表", afir_table_frames(res)),
        ("傾けと外し", tilted_vs_unbiased_compare(res)),
        ("動画ラベル bento", afir_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、傾けた障壁と外した障壁は `spatial`、"
        "静止表は `state_frames`、二つの障壁は `compare`、同一時刻は `tabs`、"
        "動画ラベルは `bento` で残す。分子の再生や GIF 系列は書かない。theme: auto は Pages 側。\n"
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
    return f"""# AFIR 模型の離散降下（静止投影）

短い動画 [人工の力で反応を探す](https://x.com/gijutsu_himitsu/status/2134487437699396013)
から、**静止で検査できる主張だけ**を取る。DFT は走らせない。SSIS
`afir_linear_bias_reference` の二重井戸に線形バイアスを足し、離散の勾配降下で傾いた障壁を下る。
力を外したあとの模型障壁も静止で残す。動画ラベル 0/96、67/96、2.1 eV、1.2 eV は
このシミュレーションの出力ではない。

## 数値受け入れ

臨界バイアスを超えると反応物 x=+1 から降下して x<0 へ進む。弱いバイアスでは反応物側に戻る。
バイアスを外すと模型障壁は B のまま。動画の eV とは別量である。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 模型障壁 B | 0 |
<!-- /errors -->

差は離散降下の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- 模型: E(x)=B(x²−1)²、B=1、F(x)=E(x)+αx
- 強いバイアス: α_crit + 0.1
- 弱いバイアス: 0.2
- 降下: η=0.05、80 歩
- 観測は既存格子点のみ

### 四枚

{steps}

[計算コード](../fluidlib/afir_model_sim.py)

## 再現手順

[GIF不要の原稿](afir-model-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.afir_model --rich-markdown > docs/afir-model-rich.md
python -m scripts.afir_model
python -m unittest discover -s tests -p 'test_afir_model.py'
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
