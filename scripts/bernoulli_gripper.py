"""Publish still-projection docs for Bernoulli gripper (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.bernoulli_gripper_guide import (
    gripper_stages_board,
    lift_compare_records,
    numeric_frames,
    pad_spatial_panels,
)
from fluidlib.bernoulli_gripper_sim import simulate_bernoulli_gripper

DOC = Path(__file__).resolve().parents[1] / "docs/bernoulli-gripper.md"
RICH = DOC.with_name("bernoulli-gripper-rich.md")


def observations():
    return simulate_bernoulli_gripper(radius_samples=16, sample_count=8)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 内縁 v_r | {res['inner_speed_mps']:.6f} |",
        f"| 内縁 Δp | {res['inner_pressure_drop_pa']:.6f} |",
        f"| 吸着力 F | {res['lift_n']:.6f} |",
        f"| Bernoulli ΔH | {_display_error(abs(res['head_residual_pa']))} |",
        f"| 放射流路の保存 | {res['channel_conserved']} |",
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
        ("つくりかた", gripper_stages_board()),
        ("隙間の影響", lift_compare_records(res)),
        ("観測コマ", numeric_frames(res)),
        ("パッド外形", [{"spatial": panel} for panel in pad_spatial_panels()]),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "段階は番号付き `card-board`、隙間対比は `compare`、受入は手送り `state_frames`、"
        "パッド外形は `spatial`。機械チャックのカタログや再生ループは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    return """# Bernoulli グリッパ（静止投影）

ノズルから薄い隙間へ押し出した空気は放射状に流れ、$v_r=Q/(2\\pi r h)$ となる。
Bernoulli で静圧が下がり、パッドは非接触で薄板を吸い上げる。
吸着力は $F=(\\rho Q^2/(4\\pi h^2))\\ln(R/r_0)$（非粘性モデル）。

この原稿はアニメーションを再生しない。段階は番号付きカード、隙間対比はパネル、
外形は `spatial` の折れ線で残す。平行・磁気・針などの機械チャックは扱わない。

## 数値受け入れ

物理の閉じた式は SSIS `bernoulli_potential_flow_reference`。ここは受入と保存則。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| placeholder | 0 |
<!-- /errors -->

差は離散化・丸めの誤差であり、粘性境界層やコアンダの証明ではない。

## 計算条件

- 流量・内外半径・隙間の既定はシミュレーション関数の既定値
- 放射流路の整数パケットは供給 → 隙間 → 周囲で総量不変

[計算コード](../fluidlib/bernoulli_gripper_sim.py)

## 再現手順

[GIF不要の原稿](bernoulli-gripper-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.bernoulli_gripper --rich-markdown > docs/bernoulli-gripper-rich.md
python -m scripts.bernoulli_gripper
python -m unittest discover -s tests -p 'test_bernoulli_gripper.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rich-markdown", action="store_true")
    parser.add_argument("--write", action="store_true", help="refresh docs/bernoulli-gripper.md")
    args = parser.parse_args(argv)
    res = observations()
    text = report(template() if args.write or not DOC.exists() else DOC.read_text(), res)
    if args.write:
        DOC.write_text(text)
    if args.rich_markdown:
        try:
            from toon import Toon  # type: ignore
        except ImportError:
            class Toon:
                def dumps(self, obj):
                    import json
                    return json.dumps(obj, ensure_ascii=False, indent=2)
        print(rich_markdown(text, res, toon=Toon()), end="")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
