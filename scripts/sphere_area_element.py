"""Publish still-projection docs for the spherical area element (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.sphere_area_element_guide import (
    LESSON_STEPS,
    discrete_vs_closed_compare,
    sphere_label_bento,
    sphere_lesson_records,
    sphere_stages_board,
    sphere_table_frames,
)
from fluidlib.sphere_area_element_sim import discrete_sphere_area, polar_band_spatial_record

DOC = Path(__file__).resolve().parents[1] / "docs/sphere-area-element.md"
RICH = DOC.with_name("sphere-area-element-rich.md")


def observations():
    return discrete_sphere_area()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 述べた半径 | {res['radius']:.12g} |",
        f"| 離散面積 | {res['discrete_area']:.12g} |",
        f"| 閉形式 4πr² | {res['closed_form_area']:.12g} |",
        f"| 相対誤差 | {res['rel_area_err']:.3e} |",
        f"| 面積を受け入れ | {str(res['area_accepted']).lower()} |",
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
        ("極方向の帯面積", [{"spatial": polar_band_spatial_record(res)}]),
        ("四枚のカード", sphere_stages_board()),
        ("手送りレッスン", sphere_lesson_records()),
        ("同一時刻の表", sphere_lesson_records(guide=False, tabs=True)),
        ("静止表", sphere_table_frames(res)),
        ("離散と閉形式", discrete_vs_closed_compare(res)),
        ("面積 bento", sphere_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、帯面積は `spatial`、"
        "静止表は `state_frames`、離散と閉形式は `compare`、同一時刻は `tabs`、"
        "面積は `bento` で残す。球の回転は書かない。theme: auto は Pages 側。\n"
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
    return f"""# 球面の面積要素（静止投影）

図 [Differential Area of a Sphere](https://x.com/mathemetica/status/2133830257669246995)
から、**静止で検査できる主張だけ**を取る。印刷パッチの辺は r dθ と r sin θ dφ、
dA = r² sin θ dθ dφ。述べた半径で面積要素を離散格子に足し、4 π r² へ近づくことを受け入れる。
これは幾何の静止であり、アニメーションではない。閉形式の正本は SSIS
`sphere_surface_element_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた半径 | 0 |
<!-- /errors -->

差は中点格子の丸めであり、連続極限の証明ではない。

## 計算条件

- 半径 r = 1
- θ 分割 36、φ 分割 72
- 中点で SSIS `spherical_area_element` を足す
- 観測は既存格子点のみ

### 四枚

{steps}

[計算コード](../fluidlib/sphere_area_element_sim.py)

## 再現手順

[GIF不要の原稿](sphere-area-element-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.sphere_area_element --rich-markdown > docs/sphere-area-element-rich.md
python -m scripts.sphere_area_element
python -m unittest discover -s tests -p 'test_sphere_area_element.py'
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
