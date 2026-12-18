"""Publish still-projection docs for Bernoulli body comparison (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.bernoulli_bodies_guide import (
    bernoulli_stages_board,
    body_compare_records,
    body_spatial_panels,
    numeric_frames,
)
from fluidlib.bernoulli_bodies_sim import simulate_bernoulli_bodies

DOC = Path(__file__).resolve().parents[1] / "docs/bernoulli-bodies.md"
RICH = DOC.with_name("bernoulli-bodies-rich.md")


def observations():
    return simulate_bernoulli_bodies(contour_samples=16, sample_count=8)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| よどみ点 Cp | {res['stagnation_cp']:.6f} |",
        f"| 赤道 Cp | {res['equator_cp']:.6f} |",
        f"| Cd（非循環） | {_display_error(abs(res['drag_coefficient']))} |",
        f"| Cl（非循環） | {_display_error(abs(res['lift_coefficient']))} |",
        f"| Bernoulli ΔH | {_display_error(abs(res['head_residual_pa']))} |",
        f"| バイパス保存 | {res['all_channels_conserved']} |",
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
        ("つくりかた", bernoulli_stages_board()),
        ("円柱 vs 翼型", body_compare_records(res)),
        ("観測コマ", numeric_frames(res)),
        ("シルエット", [{"spatial": panel} for panel in body_spatial_panels()]),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "段階は番号付き `card-board`、円柱と翼型は `compare`、Cp は手送り `state_frames`、"
        "外形は `spatial`。流線の中割りや Manim 再生は書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    return """# Bernoulli と物体まわりの流れ（静止投影）

同じ流線上では $p + \\tfrac12\\rho v^2 + \\rho g h$ が一定である。円柱のポテンシャル流では
表面速度 $|v|=2U|\\sin\\theta|$、圧力係数 $C_p=1-4\\sin^2\\theta$ となり、非循環では
抗力係数も揚力係数も 0（ダランベール）。循環 $\\Gamma$ を入れると揚力は $\\rho U\\Gamma$。

この原稿はアニメーションを再生しない。段階は番号付きカード、円と翼型は対比パネル、
外形は `spatial` の折れ線で残す。

## 数値受け入れ

物理の閉じた式は SSIS `bernoulli_potential_flow_reference`。ここは受入と保存則。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| placeholder | 0 |
<!-- /errors -->

差は離散化・積分の誤差であり、粘性伴流の証明ではない。実在の円柱抗力はポテンシャルの外。

## 計算条件

- よどみ点・赤道の $C_p$ 目標: $1$ と $-3$
- 非循環の $C_d,C_l$ 目標: $0$
- カプセル・円・翼型のバイパスは同一トポロジの整数パケット

[計算コード](../fluidlib/bernoulli_bodies_sim.py)

## 再現手順

[GIF不要の原稿](bernoulli-bodies-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.bernoulli_bodies --rich-markdown > docs/bernoulli-bodies-rich.md
python -m scripts.bernoulli_bodies
python -m unittest discover -s tests -p 'test_bernoulli_bodies.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rich-markdown", action="store_true")
    parser.add_argument("--write", action="store_true", help="refresh docs/bernoulli-bodies.md")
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
