"""Publish still-projection docs for Faraday induction acceptance (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.faraday_induction_guide import (
    LESSON_STEPS,
    faraday_lesson_records,
    faraday_stages_board,
    fd_vs_closed_compare,
    numeric_frames,
)
from fluidlib.faraday_induction_sim import (
    bar_spatial_record,
    flux_spatial_record,
    simulate_faraday_induction,
)

DOC = Path(__file__).resolve().parents[1] / "docs/faraday-induction.md"
RICH = DOC.with_name("faraday-induction-rich.md")


def observations():
    return simulate_faraday_induction(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| θ=40° の Φ/(BA) | {res['panel_flux_over_ba']:.6g} |",
        f"| |Φ/(BA) − 0.76| | {_display_error(res['panel_flux_display_error'])} |",
        f"| 静止磁石の ε | {_display_error(abs(res['still_emf_v']))} |",
        f"| 有限差分と閉形式の最大 |Δε| | {_display_error(res['max_fd_emf_error_v'])} |",
        f"| 発電機標本と NBA ω sin(ωt) | {_display_error(res['max_generator_sample_error_v'])} |",
        f"| 棒の |Δx/Δt − v| | {_display_error(res['max_bar_speed_error_mps'])} |",
        f"| 棒の |ε − BLv| | {_display_error(res['max_bar_emf_error_v'])} |",
        f"| 例 0.5×0.2×2.20 | {res['motional_example_v']:.6g} V |",
        f"| ωt=72° の ε/ε_max | {res['panel_generator_eps_over_max']:.6g} |",
        f"| |ε/ε_max − 0.95| | {_display_error(res['panel_generator_display_error'])} |",
        f"| 有限差分の許容 | {res['fd_tolerance_v']:.1e} V |",
        f"| 有限差分を受け入れ | {str(res['fd_accepted']).lower()} |",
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
        ("発電機の磁束", [{"spatial": flux_spatial_record(res)}]),
        ("動く棒の位置", [{"spatial": bar_spatial_record(res)}]),
        ("六枚のカード", faraday_stages_board()),
        ("手送りレッスン", faraday_lesson_records()),
        ("観測コマ", numeric_frames(res)),
        ("有限差分と閉形式", fd_vs_closed_compare(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "六枚は番号付き `card-board` と手送り `guide`、磁束と棒の位置は `spatial`、"
        "有限差分と閉形式は `compare`、観測は `state_frames` で残す。"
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
    return f"""# ファラデー誘導の離散受入（静止投影）

短い動画 [Electromagnetic Induction](https://x.com/cosmosarcive/status/2134148468969025800)
から、**静止で検査できる主張だけ**を取る。六枚は磁束、Faraday、Lenz、動く棒、自己誘導、交流発電機。
場のソルバや相互インダクタンスの RK4（`mutual_inductance_sim`）は使わない。
アニメーションエンジンや中割は置かない。

表示値は θ=40° で Φ=0.76 BA、N=8、B=0.5 T、L=0.2 m、例 0.5×0.2×2.20=0.22 V、
ωt=72° で ε=0.95 ε_max。面積 A と角速度 ω は動画に印刷されないので模型値として置く。

## 数値受け入れ

閉形式の正本は SSIS `faraday_induction_reference`。磁束または発電機角を固定格子で標本し、
文書化した刻み dt の中心差分 dΦ/dt を解析起電力と比べる。静止磁石では起電力 0。
動く棒は離散 Δx/Δt を BLv と比べる。発電機標本は NBA ω sin(ωt) と比べる。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| θ=40° の Φ/(BA) | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。表示 0.76 と 0.95 は丸め桁である。

## 計算条件

- 模型: B = 0.5 T、A = 0.04 m²、N = 8、ω = 2π rad/s
- 発電機格子: dt = 0.001 s、1000 歩。有限差分の許容 5e-5 V
- 動く棒: L = 0.2 m、v = 2.20 m/s、dt = 0.05 s、8 歩
- 自己誘導の A = 1e-4 m²、ℓ = 0.10 m は模型。μ₀ は Maxwell 真空の正本
- 観測は既存格子点のみ

### 六枚

{steps}

[計算コード](../fluidlib/faraday_induction_sim.py)

## 再現手順

[GIF不要の原稿](faraday-induction-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.faraday_induction --rich-markdown > docs/faraday-induction-rich.md
python -m scripts.faraday_induction
python -m unittest discover -s tests -p 'test_faraday_induction.py'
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
