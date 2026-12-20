"""Publish still-projection docs for rigid-rotor linear drag (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.rotational_drag_guide import (
    LESSON_STEPS,
    drag_label_bento,
    drag_lesson_records,
    drag_stages_board,
    drag_table_frames,
    vacuum_vs_positive_compare,
)
from fluidlib.rotational_drag_sim import (
    energy_spatial_record,
    simulate_zero_and_positive_drag,
)

DOC = Path(__file__).resolve().parents[1] / "docs/rotational-drag.md"
RICH = DOC.with_name("rotational-drag-rich.md")


def observations():
    return simulate_zero_and_positive_drag()


def table_rows(res: dict) -> list[str]:
    vacuum = res["vacuum"]
    positive = res["positive"]
    return [
        f"| 真空の b | {vacuum['drag_b']:.12g} |",
        f"| 真空の終わりの ω | {vacuum['final_omega_rad_s']:.12g} |",
        f"| 真空の終わりの E | {vacuum['final_energy_j']:.12g} |",
        f"| 真空で ω と E が一定か | {str(vacuum['zero_drag_constant']).lower()} |",
        f"| 正の抵抗の b | {positive['drag_b']:.12g} |",
        f"| 正の抵抗の終わりの E | {positive['final_energy_j']:.12g} |",
        f"| 正の抵抗で E が減ったか | {str(positive['positive_drag_decayed']).lower()} |",
        f"| 正の抵抗の E 相対誤差 | {positive['max_energy_rel_err']:.3e} |",
        f"| 閉形式に近いか | {str(positive['energy_matches_closed']).lower()} |",
        f"| 強い風を真空としたか | {str(res['strong_wind_is_vacuum_limit']).lower()} |",
        f"| 黄金螺旋が減衰を止めるか | {str(res['golden_spiral_stops_decay']).lower()} |",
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
        ("真空のエネルギー", [{"spatial": energy_spatial_record(res["vacuum"], title="真空のエネルギー")}]),
        ("正の抵抗のエネルギー", [{"spatial": energy_spatial_record(res["positive"], title="正の抵抗のエネルギー")}]),
        ("四枚のカード", drag_stages_board()),
        ("手送りレッスン", drag_lesson_records()),
        ("同一時刻の表", drag_lesson_records(guide=False, tabs=True)),
        ("静止表", drag_table_frames(res)),
        ("真空と正の抵抗", vacuum_vs_positive_compare(res)),
        ("受入 bento", drag_label_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "四枚は番号付き `card-board` と手送り `guide`、真空と正の抵抗のエネルギーは `spatial`、"
        "静止表は `state_frames`、二条件は `compare`、同一時刻は `tabs`、"
        "受入は `bento` で残す。回転の再生は書かない。theme: auto は Pages 側。\n"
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
    return f"""# 回転抵抗（静止投影）

I dω/dt = -b ω を離散積分する。b = 0 では ω とエネルギーが述べた許容内で一定、
b > 0 ではエネルギーが減り、離散エネルギーは E0 exp(-2 (b/I) t) に近い。
強い風をゼロ抵抗とはしない。黄金螺旋が減衰を止めるとは言わない。
閉形式の正本は SSIS `rigid_rotor_linear_drag_reference`。
駆動減衰振動子・スピン歳差・回転直線機構は別模型。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 真空の b | 0 |
<!-- /errors -->

差は RK4 の丸めであり、連続極限の証明ではない。

## 計算条件

- I = 1、ω0 = 10、t ∈ [0, 4]
- 真空は b = 0、正の抵抗は b = 0.2
- 強い風の対照は b = 1（真空ではない）
- 観測は既存格子点のみ

### 四枚

{steps}

[計算コード](../fluidlib/rotational_drag_sim.py)

## 再現手順

[GIF不要の原稿](rotational-drag-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotational_drag --rich-markdown > docs/rotational-drag-rich.md
python -m scripts.rotational_drag
python -m unittest discover -s tests -p 'test_rotational_drag.py'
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
