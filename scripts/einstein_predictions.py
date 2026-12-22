"""Publish still-projection docs for Einstein predictions (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.einstein_predictions_guide import (
    catalog_frames,
    confirmed_compare,
    einstein_stages_board,
    numeric_frames,
)
from fluidlib.einstein_predictions_sim import simulate_einstein_predictions

DOC = Path(__file__).resolve().parents[1] / "docs/einstein-predictions.md"
RICH = DOC.with_name("einstein-predictions-rich.md")


def observations():
    return simulate_einstein_predictions(sample_count=4)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 影/地平線比 √27/2 | {res['shadow_over_horizon']:.6f} |",
        f"| 影比の誤差 | {_display_error(res['shadow_ratio_error'])} |",
        f"| Lorentz 因子の最大誤差 | {_display_error(res['max_lorentz_factor_error'])} |",
        f"| 確認済 | {res['confirmed_count']} |",
        f"| 未確認 | {res['unconfirmed_count']} |",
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
        ("つくりかた", einstein_stages_board()),
        ("確認済 vs 未確認", confirmed_compare(res)),
        ("時間遅れと影比", numeric_frames(res)),
        ("予測カタログ", catalog_frames(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "6 予測は番号付き `card-board`、確認/未確認は `compare`、"
        "β と影比は手送り `state_frames`。時空の中割りは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    return """# Einstein の予測（静止投影）

Einstein の方程式は 6 つの奇妙な帰結を予言し、うち 4 つが観測された。
固有時間 $d\\tau = dt\\sqrt{1-v^2/c^2}$、Schwarzschild 影は地平線の約 2.6 倍
（厳密には $\\sqrt{27}/2$）。白ホールとワームホールは解として妥当だが未観測。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマで残す。

## 数値受け入れ

物理の閉じた式は SSIS `einstein_gr_reference`。数学命題は Aoi `research/einstein-predictions`。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 影/地平線比 √27/2 | 2.598076 |
| 影比の誤差 | `< 1e-12` |
| Lorentz 因子の最大誤差 | `< 1e-12` |
| 確認済 | 4 |
| 未確認 | 2 |
<!-- /errors -->

差は浮動小数の丸めであり、場の方程式の数値解ではない。

## 計算条件

- β 標本: 0, 0.3, 0.6, 0.9
- 影/地平線比目標: $\\sqrt{27}/2$

[計算コード](../fluidlib/einstein_predictions_sim.py)

## 再現手順

[GIF不要の原稿](einstein-predictions-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.einstein_predictions --rich-markdown > docs/einstein-predictions-rich.md
python -m scripts.einstein_predictions
python -m unittest discover -s tests -p 'test_einstein_predictions.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write docs/einstein-predictions.md")
    parser.add_argument("--rich-markdown", action="store_true")
    args = parser.parse_args(argv)
    res = observations()
    source = DOC.read_text(encoding="utf-8") if DOC.is_file() else template()
    if args.rich_markdown:
        try:
            import toon  # type: ignore
        except ImportError:
            toon = None
        if toon is None:
            print(report(source if DOC.is_file() else template(), res))
            return 0
        print(rich_markdown(source if DOC.is_file() else template(), res, toon=toon), end="")
        return 0
    text = report(source if DOC.is_file() else template(), res)
    if args.write or not DOC.is_file():
        DOC.write_text(text, encoding="utf-8")
        print(f"wrote {DOC}")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
