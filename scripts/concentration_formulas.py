"""Publish still-projection docs for conserved concentration counts."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.concentration_guide import (
    concentration_lesson_frames,
    concentration_state_frames,
)
from fluidlib.concentration_particles_sim import simulate_concentration_cases

DOC = Path(__file__).resolve().parents[1] / "docs/concentration-formulas.md"
RICH = DOC.with_name("concentration-formulas-rich.md")


def observations():
    return simulate_concentration_cases()


def rich_markdown(*, toon) -> str:
    cases = observations()
    blocks = [
        ("レッスン", concentration_lesson_frames()),
        ("二標本", concentration_state_frames(cases)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [
        DOC.read_text(encoding="utf-8").split("## 再現手順", 1)[0].rstrip() + "\n",
        "## 静止投影（アニメーションなし）\n",
    ]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    cases = observations()
    dilute = cases["薄い"]
    rich = cases["濃い"]
    return f"""# 四つの濃度の式（粒子保存の静止投影）

モル濃度・質量モル濃度・モル分率・質量パーセントを、溶質/溶媒の粒子数と質量の保存で受け入れる。
定義の代数は Aoi、密度を介した換算は SciSeqInfSuites。

## 標本

| 状態 | 粒子合計 | M | m | x | mass% |
|:---|---:|---:|---:|---:|---:|
| 薄い | {int(dilute['total_particles'])} | {dilute['molarity_mol_l']:.4f} | {dilute['molality_mol_kg']:.4f} | {dilute['mole_fraction']:.4f} | {dilute['mass_percent']:.4f} |
| 濃い | {int(rich['total_particles'])} | {rich['molarity_mol_l']:.4f} | {rich['molality_mol_kg']:.4f} | {rich['mole_fraction']:.4f} | {rich['mass_percent']:.4f} |

[計算コード](../fluidlib/concentration_particles_sim.py)

## 再現手順

[GIF不要の原稿](concentration-formulas-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.concentration_formulas --rich-markdown > docs/concentration-formulas-rich.md
python -m scripts.concentration_formulas
python -m unittest discover -s tests -p 'test_concentration_formulas.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true")
    mode.add_argument("--init", action="store_true")
    args = parser.parse_args()
    if args.init or not DOC.exists():
        DOC.write_text(template(), encoding="utf-8")
    if args.rich_markdown:
        import toon_format as toon

        if not DOC.exists():
            DOC.write_text(template(), encoding="utf-8")
        print(rich_markdown(toon=toon), end="")
        raise SystemExit(0)
    DOC.write_text(template(), encoding="utf-8")
