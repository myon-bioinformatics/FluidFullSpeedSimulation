"""Publish still-projection docs for Gamma quadrature acceptance (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.gamma_quadrature_guide import (
    LESSON_STEPS,
    gamma_lesson_records,
    gamma_stages_board,
    gamma_table_frames,
    quad_vs_gamma_compare,
    residual_bento,
)
from fluidlib.gamma_quadrature_sim import gamma_spatial_record, simulate_gamma_quadrature

DOC = Path(__file__).resolve().parents[1] / "docs/gamma-quadrature.md"
RICH = DOC.with_name("gamma-quadrature-rich.md")


def observations():
    return simulate_gamma_quadrature()


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    rows = [
        f"| 最大 |求積 − math.gamma| | {_display_error(res['max_quad_error'])} |",
        f"| 求積を受け入れ | {str(res['quad_accepted']).lower()} |",
        f"| 求積の Γ(1/2) | {res['half_quadrature']:.12g} |",
        f"| √π | {res['sqrt_pi']:.12g} |",
        f"| |求積 Γ(1/2) − √π| | {_display_error(res['half_error'])} |",
        f"| |math.gamma(1/2) − √π| | {_display_error(res['half_gamma_error'])} |",
        f"| 最大 |Γ(n+1) − n!| | {_display_error(res['max_factorial_error'])} |",
        f"| 最大 |求積(n+1) − n!| | {_display_error(res['max_factorial_quad_error'])} |",
        f"| 階乗を受け入れ | {str(res['factorial_accepted']).lower()} |",
        f"| 求積の許容 | {res['quad_tolerance']:.1e} |",
    ]
    for row in res["rows"]:
        rows.append(
            f"| z={row['z']:g} の求積 | {row['quadrature']:.12g} |"
        )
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
        ("求積の標本", [{"spatial": gamma_spatial_record(res)}]),
        ("四枚のカード", gamma_stages_board()),
        ("手送りレッスン", gamma_lesson_records()),
        ("同一時刻の表", gamma_lesson_records(guide=False, tabs=True)),
        ("静止表", gamma_table_frames(res)),
        ("求積と math.gamma", quad_vs_gamma_compare(res)),
        ("残差 bento", residual_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、求積標本は `spatial`、"
        "静止表は `state_frames`、求積と math.gamma は `compare`、同一時刻は `tabs`、"
        "残差は `bento` で残す。|Γ| の 3D や GIF 系列は書かない。theme: auto は Pages 側。\n"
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
    still_rows = "\n".join(
        f"| {z:g} |  |"
        for z in (0.5, 1.5, 2.5, 3.7)
    )
    return f"""# ガンマ関数の離散求積（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の求積と静止投影だけを置く。
> Aoi `main` にガンマ関数の命題フォルダはまだ無い。名前だけの再利用はしない。
> SSIS に Gamma モジュールは置かない。

短い動画 [Gamma](https://x.com/mathemetica/status/2134091357312709026)
から、**静止で検査できる主張だけ**を取る。∫ t^(z−1) e^(−t) dt をいくつかの正の実数 z で求積し、
`math.gamma` と比べる。Γ(n+1)=n! と Γ(1/2)≈√π を記録する。|Γ| の 3D アニメーションは置かない。

## 数値受け入れ

t = u² と置いて Γ(z) = 2 ∫_0^∞ u^(2z−1) e^(−u²) du とし、文書化した区間と分割の複合 Simpson で求積する。
これはオイラー積分の離散評価であり、連続極限の証明ではない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 |求積 − math.gamma| | 0 |
<!-- /errors -->

### 静止表

| z | 求積 |
|:---|---:|
{still_rows}

差は離散求積の丸めである。

## 計算条件

- z = 0.5, 1.5, 2.5, 3.7
- u の上限 8、分割 20000（偶数）
- 求積の許容 1e-10
- 階乗は n=1..5
- 観測は既存格子点のみ

### 四枚

{steps}

[計算コード](../fluidlib/gamma_quadrature_sim.py)

## 再現手順

[GIF不要の原稿](gamma-quadrature-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gamma_quadrature --rich-markdown > docs/gamma-quadrature-rich.md
python -m scripts.gamma_quadrature
python -m unittest discover -s tests -p 'test_gamma_quadrature.py'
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
