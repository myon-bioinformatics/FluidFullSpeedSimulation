"""Publish still-projection docs for the taut-string Todai impulse (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.taut_string_guide import (
    TAUT_STRING_STEPS,
    numeric_frames,
    restitution_compare,
    taut_string_lesson_records,
    taut_string_stages_board,
)
from fluidlib.taut_string_sim import (
    after_spatial_record,
    before_spatial_record,
    simulate_taut_string,
)

DOC = Path(__file__).resolve().parents[1] / "docs/taut-string.md"
RICH = DOC.with_name("taut-string-rich.md")


def observations():
    return simulate_taut_string(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| u1（弾性・衝突経由） | {res['u1_mps']:.6g} m/s |",
        f"| u2（弾性・衝突経由） | {res['u2_mps']:.6g} m/s |",
        f"| |u1 − 弾性閉形式| | {_display_error(res['u1_error'])} |",
        f"| |u2 − 弾性閉形式| | {_display_error(res['u2_error'])} |",
        f"| |Δ運動量| | {_display_error(res['momentum_error'])} |",
        f"| |ΔKE| | {_display_error(res['kinetic_energy_error'])} |",
        f"| |Δ重心速度| | {_display_error(res['com_error'])} |",
        f"| |u1 − (−v1/2)| | {_display_error(res['exam_u1_error'])} |",
        f"| |u2 − v1/2| | {_display_error(res['exam_u2_error'])} |",
        f"| 撃力後に糸がたるむ | {str(res['slack_after']).lower()} |",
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
        ("張る直前", [{"spatial": before_spatial_record(res)}]),
        ("弾性撃力の直後", [{"spatial": after_spatial_record(res)}]),
        ("段階カード", taut_string_stages_board()),
        ("手送りレッスン", taut_string_lesson_records()),
        ("観測コマ", numeric_frames(res)),
        ("弾性と共通速度", restitution_compare(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "段階は番号付き `card-board` と手送り `guide`、張る直前と直後の高さと速さは `spatial`、"
        "弾性 e=1 と共通速度は `compare`、観測は `state_frames` で残す。GIF 系列や再生ループは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in TAUT_STRING_STEPS.items()
    )
    return f"""# 糸がピンと張った瞬間（静止投影）

短い動画 [糸がピンと張った瞬間、2つの球はどう動く？](https://www.youtube.com/shorts/RuNayGfQ698)
（2016 東大理系: 質量 m と 3m の二球を軽い糸でつなぐ）から、**静止で検査できる主張だけ**を取る。
糸が張った瞬間は弾性撃力（コメントの跳ね返り定数 1）として扱う。アニメーションエンジンや中割は置かない。

張る直前は上球が速さ v1 で上昇し、下球は静止。直後は u1=−v1/2、u2=v1/2。
重心速度 v1/4 は変わらず、そのあと糸は再びたるむ。

## 数値受け入れ

閉形式と弾性衝突の正本は SSIS `taut_string_reference`（`taut_impulse_via_collision` は
`collide_spheres` の e=1）。運動量・運動エネルギー・重心速度の保存、試験の速さ、撃力後のたるみを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| u1（弾性・衝突経由） | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。壁衝突と二体ばねは別模型として残す。

## 計算条件

- 質量: 上球 1 kg、下球 3 kg（試験の m と 3m）
- 張る直前: v1 = 2 m/s、v2 = 0
- 糸の自然長 1 m、時間刻み 0.05 s、張る前 4 歩・張ったあと 4 歩
- 観測は既存格子点のみ。撃力は張った瞬間の離散イベント

### 段階

{steps}

[計算コード](../fluidlib/taut_string_sim.py)

## 再現手順

[GIF不要の原稿](taut-string-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.taut_string --rich-markdown > docs/taut-string-rich.md
python -m scripts.taut_string
python -m unittest discover -s tests -p 'test_taut_string.py'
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
