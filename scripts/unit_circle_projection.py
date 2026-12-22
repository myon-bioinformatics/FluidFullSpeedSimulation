"""Publish still-projection docs for unit-circle sin/cos separation (no animation)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fluidlib.unit_circle_projection_guide import (
    UC_STEPS,
    independent_layout_compare,
    independent_spatial_panels,
    plotly_timeline_payload,
    residual_summary,
    theta_state_frames,
    uc_lesson_records,
    uc_stages_board,
)
from fluidlib.unit_circle_projection_sim import simulate_unit_circle_projection

DOC = Path(__file__).resolve().parents[1] / "docs/unit-circle-projection.md"
RICH = DOC.with_name("unit-circle-projection-rich.md")
PLOTLY_JSON = DOC.with_name("unit-circle-projection-plotly.json")


def observations():
    return simulate_unit_circle_projection(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| |cos²+sin² − 1| max | {_display_error(res['unit_circle_error'])} |",
        f"| ランドマーク誤差 | {_display_error(res['landmark_error'])} |",
        f"| 螺旋 xy と独立系列の差 | {_display_error(res['helix_xy_error'])} |",
        f"| 標本数 | {res['samples']} |",
        f"| 周回数 | {res['turns']} |",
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
        ("独立描写（円 / cos / sin）", independent_spatial_panels(res)),
        ("つくりかた", uc_stages_board()),
        ("手送りレッスン", uc_lesson_records()),
        ("独立描写の layout compare", independent_layout_compare(res)),
        ("θ 標本", theta_state_frames(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "円・コサイン・サインは独立の `spatial`。段階は `card-board` と手送り `guide`。"
        "3D 螺旋は Plotly 図形 JSON のみ（MAKIMONO `plotly` に渡す）。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    parts.append("### 3D タイムライン（MAKIMONO plotly）\n")
    parts.append(
        "図形ペイロードは `docs/unit-circle-projection-plotly.json`。"
        "ブラウザでは巻物の `plotly` を build して `newPlot` に渡す。\n"
    )
    parts.append("```json\n" + json.dumps(plotly_timeline_payload(res)["makimono"], ensure_ascii=False, indent=2) + "\n```\n")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in UC_STEPS.items()
    )
    return f"""# 単位円と sin / cos の分離（静止投影）

単位円上の点 (cos θ, sin θ) を、円そのものと、横方向のコサイン・高さ方向のサインに
独立して描き分ける。θ を第 3 軸に伸ばすと螺旋になり、床と壁への影がそれぞれ cos / sin。

数学恒等式の正本は [Aoi `research/euler-formula`](https://github.com/myon-bioinformatics/Aoi/tree/main/research/euler-formula)（E1–E5）。
物理閉形式は置かない。FFSS は離散標本の受入と静止投影、および 3D 用 Plotly 図形 JSON。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| |cos²+sin² − 1| max | |
<!-- /errors -->

差は浮動小数の丸めであり、連続極限の証明ではない。再生ループや自作 WebGL は置かない。

## 計算条件

- 半径 1（※半径を1としたとき）
- θ ∈ [0, 4π]（既定 2 周）、標本 128
- 観測は既存 θ 格子点のみ

### 導出の段階

{steps}

[計算コード](../fluidlib/unit_circle_projection_sim.py)

## 3D タイムライン（巻物 plotly）

自作の 3D タイムラインエンジンは置かない。図形は Plotly schema の `scatter3d` で出し、
[MAKIMONO の登録モジュール `plotly`](https://github.com/myon-bioinformatics/MAKIMONO/blob/main/docs/browser-modules.md) に渡す。

```sh
# MAKIMONO 側で plotly を build したうえで newPlot(root, data, layout)
python -m scripts.unit_circle_projection --plotly-json
```

生成物: [unit-circle-projection-plotly.json](unit-circle-projection-plotly.json)

## 再現手順

[GIF不要の原稿](unit-circle-projection-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.unit_circle_projection --rich-markdown > docs/unit-circle-projection-rich.md
python -m scripts.unit_circle_projection
python -m unittest discover -s tests -p 'test_unit_circle_projection.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
    mode.add_argument("--write", action="store_true", help="Write docs/unit-circle-projection.md")
    mode.add_argument("--plotly-json", action="store_true", help="Write docs/unit-circle-projection-plotly.json only")
    args = parser.parse_args(argv)
    res = observations()
    figure = plotly_timeline_payload(res)
    if args.plotly_json:
        PLOTLY_JSON.write_text(json.dumps(figure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {PLOTLY_JSON}")
        return 0
    source = DOC.read_text(encoding="utf-8") if DOC.is_file() else template()
    if args.init or not DOC.exists():
        source = template()
        DOC.write_text(report(source, res), encoding="utf-8")
        source = DOC.read_text(encoding="utf-8")
    if args.rich_markdown:
        try:
            import toon_format as toon
        except ModuleNotFoundError:
            print(report(source, res), end="")
            return 0
        print(rich_markdown(source, res, toon=toon), end="")
        return 0
    text = report(source, res)
    DOC.write_text(text, encoding="utf-8")
    PLOTLY_JSON.write_text(json.dumps(figure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {DOC}")
    print(f"wrote {PLOTLY_JSON}")
    _ = residual_summary(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
