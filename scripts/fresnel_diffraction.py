"""Publish still-projection docs for Fresnel diffraction intensity (no spiral animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.fresnel_diffraction_guide import (
    LESSON_STEPS,
    fresnel_lesson_records,
    fresnel_residual_bento,
    fresnel_stages_board,
    fresnel_table_frames,
    sample_vs_closed_compare,
)
from fluidlib.fresnel_diffraction_sim import intensity_spatial_record, simulate_fresnel_diffraction

DOC = Path(__file__).resolve().parents[1] / "docs/fresnel-diffraction.md"
RICH = DOC.with_name("fresnel-diffraction-rich.md")


def observations():
    return simulate_fresnel_diffraction()


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 最大 |標本 − 閉形式| | {_display_error(res['max_intensity_error'])} |",
        f"| 強度を受け入れ | {str(res['intensity_accepted']).lower()} |",
        f"| 影の縁 I | {res['shadow_edge_intensity']:.12g} |",
        f"| 影の縁を受け入れ | {str(res['shadow_edge_accepted']).lower()} |",
        f"| 模型の第一峰 t | {res['peak_t']:.12g} |",
        f"| 模型の第一峰 I | {res['peak_intensity']:.12g} |",
        f"| 動画ラベル 1.37 | {res['video_first_peak_label']:.12g} |",
        f"| |峰 − 動画 1.37| | {_display_error(res['peak_vs_video_label'])} |",
        f"| 螺旋を動かしたか | {str(res['spiral_animated']).lower()} |",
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
        ("強度曲線", [{"spatial": intensity_spatial_record(res)}]),
        ("四枚のカード", fresnel_stages_board()),
        ("手送りレッスン", fresnel_lesson_records()),
        ("同一時刻の表", fresnel_lesson_records(guide=False, tabs=True)),
        ("静止表", fresnel_table_frames(res)),
        ("標本と閉形式", sample_vs_closed_compare(res)),
        ("残差 bento", fresnel_residual_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、強度曲線は `spatial`、"
        "静止表は `state_frames`、標本と閉形式は `compare`、同一時刻は `tabs`、"
        "残差は `bento` で残す。螺旋の再生や GIF 系列は書かない。theme: auto は Pages 側。\n"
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
    return f"""# フレネル回折の離散強度（静止投影）

短い動画 [One spiral shapes road bends and light fringes](https://x.com/matheorems/status/2134241447981527490)
から、**静止で検査できる主張だけ**を取る。画面の強度は I = 1/2 |chord|²。第一峰の印刷は 1.37。
螺旋の端は Cornu 螺旋の眼。物理の強度閉形式は SSIS `fresnel_diffraction_reference`。
離散標本をその閉形式と比べ、強度曲線だけを静止で残す。螺旋は動かさない。

## 数値受け入れ

文書化した t 格子で (C(t), S(t)) を取り、弦の規則から標本強度を作る。SSIS の
`fresnel_knife_edge_intensity` と比べる。これは離散標本の照合であり、連続極限の証明ではない。
動画の 1.37 は表示ラベルであり、模型をその桁に合わせていない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 |標本 − 閉形式| | 0 |
<!-- /errors -->

差は離散標本の丸めである。

## 計算条件

- t = −2, −1, 0, 0.5, 1.22, 2, 4, 8
- 強度の許容 1e-12
- 観測は既存格子点のみ
- 螺旋の再生はしない

### 四枚

{steps}

[計算コード](../fluidlib/fresnel_diffraction_sim.py)

## 再現手順

[GIF不要の原稿](fresnel-diffraction-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.fresnel_diffraction --rich-markdown > docs/fresnel-diffraction-rich.md
python -m scripts.fresnel_diffraction
python -m unittest discover -s tests -p 'test_fresnel_diffraction.py'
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
