"""Publish still-projection docs for the golden spiral (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.golden_spiral_guide import (
    LESSON_STEPS,
    quarter_turn_compare,
    spiral_label_bento,
    spiral_lesson_records,
    spiral_stages_board,
    spiral_table_frames,
)
from fluidlib.golden_spiral_sim import (
    DEFAULT_RATIO_TOL,
    radius_spatial_record,
    sample_golden_spiral,
    spiral_spatial_record,
)

DOC = Path(__file__).resolve().parents[1] / "docs/golden-spiral.md"
RICH = DOC.with_name("golden-spiral-rich.md")


def observations():
    return sample_golden_spiral()


def table_rows(res: dict) -> list[str]:
    # As in the residue-theorem report, do not publish platform-dependent
    # roundoff as significant digits. Keep the measured error in observations.
    error = res['max_quarter_ratio_err']
    display_error = f"`< {DEFAULT_RATIO_TOL:g}`" if 0 <= error < DEFAULT_RATIO_TOL else f"{error:.3e}"
    return [
        f"| 述べた a | {res['a']:.12g} |",
        f"| φ | {res['golden_ratio']:.12g} |",
        f"| k | {res['growth_rate']:.12g} |",
        f"| 四分の一回転比の最大誤差 | {display_error} |",
        f"| 四分の一回転を受け入れ | {str(res['quarter_turn_accepted']).lower()} |",
        f"| 幾何か | {str(res['is_geometry']).lower()} |",
        f"| 減衰則か | {str(res['is_dissipation_law']).lower()} |",
        f"| 黄金回転がエネルギーを保存するか | {str(res['golden_spin_conserves_energy']).lower()} |",
        f"| 回転抵抗の減衰を止めるか | {str(res['stops_rotational_drag_decay']).lower()} |",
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
        ("螺旋の平面標本", [{"spatial": spiral_spatial_record(res)}]),
        ("半径 r(θ)", [{"spatial": radius_spatial_record(res)}]),
        ("四枚のカード", spiral_stages_board()),
        ("手送りレッスン", spiral_lesson_records()),
        ("同一時刻の表", spiral_lesson_records(guide=False, tabs=True)),
        ("静止表", spiral_table_frames(res)),
        ("四分の一回転", quarter_turn_compare(res)),
        ("受入 bento", spiral_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、螺旋と半径は `spatial`、"
        "静止表は `state_frames`、四分の一回転は `compare`、同一時刻は `tabs`、"
        "受入は `bento` で残す。螺旋は動かさない。theme: auto は Pages 側。\n"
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
    return f"""# 黄金螺旋（静止投影）

r(θ) = a exp(k θ)、k = 2 ln(φ)/π。四分の一回転で半径が φ 倍になることを
離散標本で受け入れる。これは幾何であり、エネルギー保存ではない。黄金螺旋は
回転抵抗の減衰を止めない。閉形式の正本は SSIS `golden_spiral_geometry_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた a | 0 |
<!-- /errors -->

差は閉形式標本の丸めであり、減衰の模型ではない。

## 計算条件

- a = 1
- θ ∈ [0, 2π]、17 点
- 観測は既存格子点と四分の一回転の対のみ

### 四枚

{steps}

[計算コード](../fluidlib/golden_spiral_sim.py)

## 再現手順

[GIF不要の原稿](golden-spiral-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.golden_spiral --rich-markdown > docs/golden-spiral-rich.md
python -m scripts.golden_spiral
python -m unittest discover -s tests -p 'test_golden_spiral.py'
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
