"""Publish still-projection docs for five illustrative experiments (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.five_magic_experiments_guide import (
    LESSON_STEPS,
    falling_vs_rest_compare,
    five_label_bento,
    five_lesson_records,
    five_stages_board,
    five_table_frames,
)
from fluidlib.five_magic_experiments_sim import chain_spatial_record, observe_five_magic_experiments

DOC = Path(__file__).resolve().parents[1] / "docs/five-magic-experiments.md"
RICH = DOC.with_name("five-magic-experiments-rich.md")


def observations():
    return observe_five_magic_experiments()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 波速を印刷したか | {str(res['printed_wave_speed']).lower()} |",
        f"| 結晶成長速度を印刷したか | {str(res['printed_crystal_rate']).lower()} |",
        f"| 波長を印刷したか | {str(res['printed_wavelength']).lower()} |",
        f"| スナップ遅れを印刷したか | {str(res['printed_snap_delay']).lower()} |",
        f"| 波速を捏造したか | {str(res['invented_wave_speed']).lower()} |",
        f"| 結晶成長を捏造したか | {str(res['invented_crystal_growth']).lower()} |",
        f"| 波長を捏造したか | {str(res['invented_wavelength']).lower()} |",
        f"| スナップ遅れを捏造したか | {str(res['invented_snap_delay']).lower()} |",
        f"| 閉形式ピーク質量 | {res['closed_peak_scale_mass_kg']:.12g} |",
        f"| 閉形式静止質量 | {res['closed_rest_scale_mass_kg']:.12g} |",
        f"| 離散ピーク質量 | {res['discrete_peak_scale_mass_kg']:.6g} |",
        f"| 離散平均質量 | {res['discrete_mean_scale_mass_kg']:.6g} |",
        f"| 動画ラベル 1.59 Mg | {res['video_falling_mg']:.2f} |",
        f"| 動画ラベル 1.00 Mg | {res['video_rest_mg']:.2f} |",
        f"| 模型が 1.59 を再現するか | {str(res['model_reproduces_video_1_59']).lower()} |",
        f"| 既存落下鎖シムを再利用したか | {str(res['reused_falling_chain_sim']).lower()} |",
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
        ("落下鎖の閉形式標本", [{"spatial": chain_spatial_record(res)}]),
        ("五枚のカード", five_stages_board()),
        ("手送りレッスン", five_lesson_records()),
        ("同一時刻の表", five_lesson_records(guide=False, tabs=True)),
        ("静止表", five_table_frames(res)),
        ("落下と静止", falling_vs_rest_compare(res)),
        ("動画ラベル bento", five_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "五枚は番号付き `card-board` と手送り `guide`、落下鎖の閉形式標本は `spatial`、"
        "静止表は `state_frames`、落下と静止は `compare`、同一時刻は `tabs`、"
        "動画ラベルは `bento` で残す。波・結晶・裂け目・殻の再生ループは書かない。theme: auto は Pages 側。\n"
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
    return f"""# 魔法のように見える五つの実験（静止投影）

短い動画 [Five Physics Experiments That Look Like Magic](https://x.com/rwphysics/status/2134352289829937424)
から、**静止で検査できる主張だけ**を取る。フッタは Illustrative models · Time scales vary by experiment。
波速・結晶の成長速度・裂け目の波長・スナップの遅れは印刷されていないので、模型も測ったふりをしない。
落下鎖は既存の `fluidlib.falling_chain_sim` と SSIS `falling_chain_reference` を再利用する。
動画の 1.59 Mg と 1.00 Mg はこのシミュレーションの出力ではない。

## 数値受け入れ

落下鎖の離散ピークは約 3M、時間平均は約 1M。閉形式は落下中 3M·(x/L)、静止 M。
動画ラベル 1.59 Mg は模型をその桁に合わせていない。印刷の無い量は false のまま残す。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 閉形式ピーク質量 | 0 |
<!-- /errors -->

差は離散積分の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- 鎖: M = 1 kg、L = 1 m、既存 `simulate_falling_chain`
- 閉形式標本: 落下区間の既存分点と、落下後 1.25 T
- 波・結晶・裂け目・殻: 印刷ラベルのみ
- 観測は既存格子点のみ

### 五枚

{steps}

[計算コード](../fluidlib/five_magic_experiments_sim.py)

## 再現手順

[GIF不要の原稿](five-magic-experiments-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.five_magic_experiments --rich-markdown > docs/five-magic-experiments-rich.md
python -m scripts.five_magic_experiments
python -m unittest discover -s tests -p 'test_five_magic_experiments.py'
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
