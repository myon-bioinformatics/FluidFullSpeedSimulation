"""Publish still-projection docs for tennis-racket intermediate-axis acceptance (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.tennis_racket_guide import (
    LESSON_STEPS,
    omega_tilt_frames,
    residual_bento,
    stable_vs_intermediate_compare,
    tennis_lesson_records,
    tennis_stages_board,
)
from fluidlib.tennis_racket_sim import (
    omega_spatial_record,
    simulate_tennis_racket,
    tilt_spatial_record,
)

DOC = Path(__file__).resolve().parents[1] / "docs/tennis-racket.md"
RICH = DOC.with_name("tennis-racket-rich.md")


def observations():
    return simulate_tennis_racket(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 軸写像 ω2=q, I2=Iy | {res['mapped_axis2']['q_rad_s']:.6g} / {res['mapped_axis2']['iy_kg_m2']:.6g} |",
        f"| λ | {res['lambda_s_inv']:.6g} s⁻¹ |",
        f"| |λ − 印刷 6.5| | {_display_error(res['lambda_vs_printed'])} |",
        f"| 最大 |Δ|L|| | {_display_error(res['max_l_error'])} |",
        f"| 最大 |ΔT| | {_display_error(res['max_ke_error'])} |",
        f"| 保存を受け入れ | {str(res['conservation_accepted']).lower()} |",
        f"| 軸2 の ω2 が反転 | {str(res['omega2_reversed']).lower()} |",
        f"| 軸2 の最大傾き | {res['axis2_max_tilt_deg']:.6g}° |",
        f"| 軸1 の最大傾き | {res['axis1_max_tilt_deg']:.6g}° |",
        f"| 軸3 の最大傾き | {res['axis3_max_tilt_deg']:.6g}° |",
        f"| 測定した平均反転間隔 | {res['mean_flip_interval_s']:.6g} s |",
        f"| |測定間隔 − 印刷 1.7| | {_display_error(res['flip_vs_printed_s'])} |",
        f"| 模型 nudge 比 | {res['nudge_fraction']:.6g} |",
        f"| nudge は動画印刷か | {str(res['nudge_printed_on_video']).lower()} |",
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
        ("中間軸の ω", [{"spatial": omega_spatial_record(res)}]),
        ("中間軸の傾き", [{"spatial": tilt_spatial_record(res)}]),
        ("五枚のカード", tennis_stages_board()),
        ("手送りレッスン", tennis_lesson_records()),
        ("同一時刻の軸", tennis_lesson_records(guide=False, tabs=True)),
        ("ω と傾きのコマ", omega_tilt_frames(res)),
        ("安定軸と中間軸", stable_vs_intermediate_compare(res)),
        ("残差 bento", residual_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "五枚は番号付き `card-board` と手送り `guide`、ω と傾きは `spatial` と `state_frames`、"
        "安定軸と中間軸は `compare`、同一時刻の軸は `tabs`、残差は `bento` で残す。"
        "GIF 系列や再生ループは書かない。theme: auto は Pages 側。\n"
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
    return f"""# テニスラケット中間軸の離散受入（静止投影）

短い動画 [tennis racket / intermediate axis](https://x.com/matharium/status/2134322616655626269)
から、**静止で検査できる主張だけ**を取る。I1=0.42、I2=0.75、I3=1.15。軸2 が中間で不安定、
軸1 と軸3 は安定。自転は 2 turns/s。印刷 λ は 6.5 s⁻¹、反転間隔は 1.7 s。
キャプションの 1% nudge は動画に印刷されないので、使うときは模型値と書く。
アニメーションエンジンや中割は置かない。`rigid_body_6dof_sim` は姿勢の受入であり、ここへ折り込まない。

動画の軸は SSIS の (p, q, r) に写す。軸1（横棒）は ω1=p・I1=Ix、軸2（中間）は ω2=q・I2=Iy、
軸3（柄）は ω3=r・I3=Iz。

## 数値受け入れ

閉形式の正本は SSIS `tennis_racket_reference`（Euler RHS は `rigid_body_6dof_reference`）。
トルクなし Euler 方程式を `rk4_step` で積分し、|L| と回転エネルギーの保存を文書化した許容で見る。
軸2 まわりでは模型の小さな nudge で ω2 が反転し、軸2 の傾きが約 180° まで行く。
測定した反転間隔は印刷 1.7 s との照合として残し、模型を 1.7 s に合わせない。
軸1 と軸3 の自転は初期軸の近くに留まる。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| λ | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。印刷 6.5 と 1.7 は画面の桁である。

## 計算条件

- 模型: I = (0.42, 0.75, 1.15)、Ω = 4π rad/s（2 turns/s）
- 格子: dt = 0.001 s、8000 歩
- nudge 比 0.01 は模型値。動画の測定ではない
- |L| の許容 1e-8、回転エネルギーの許容 1e-8
- 安定軸の傾き許容 5°。傾きは保存された L 方向との角
- 観測は既存格子点のみ

### 五枚

{steps}

[計算コード](../fluidlib/tennis_racket_sim.py)

## 再現手順

[GIF不要の原稿](tennis-racket-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.tennis_racket --rich-markdown > docs/tennis-racket-rich.md
python -m scripts.tennis_racket
python -m unittest discover -s tests -p 'test_tennis_racket.py'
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
