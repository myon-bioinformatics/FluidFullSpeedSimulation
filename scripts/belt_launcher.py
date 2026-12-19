"""Publish still-projection docs for the finite belt launcher (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.belt_launcher_guide import (
    LESSON_STEPS,
    belt_launcher_lesson_records,
    belt_launcher_stages_board,
    conservation_bento,
    finite_vs_infinite_compare,
    numeric_frames,
)
from fluidlib.belt_launcher_sim import (
    belt_shot_spatial_record,
    remaining_spatial_record,
    simulate_belt_launcher,
)

DOC = Path(__file__).resolve().parents[1] / "docs/belt-launcher.md"
RICH = DOC.with_name("belt-launcher-rich.md")


def observations():
    return simulate_belt_launcher(sample_count=8)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    shot = res["one_shot"]
    return [
        f"| マガジン容量 | {res['magazine']} |",
        f"| 最終 fired | {res['fired_final']} |",
        f"| 最終 remaining | {res['remaining_final']} |",
        f"| 保存誤差 最大 | {_display_error(float(res['max_conservation_error']))} |",
        f"| 遅れ T 残差 最大 | {_display_error(res['max_delay_residual_s'])} |",
        f"| 格子上の遅れ残差 最大 | {_display_error(res['max_tick_delay_residual_s'])} |",
        f"| 空倉後の追加発射 | {res['extra_shots_after_empty']} |",
        f"| 無限連射を否定 | {res['infinite_falsified']} |",
        f"| 詰まり時 fired | {res['jam_fired_final']} |",
        f"| 1 発 Verlet 相対エネルギー誤差 | {_display_error(shot['verlet_max_rel_energy_err'])} |",
        f"| 1 発 |閉形式飛距離 − Verlet| | {shot['range_error_m']:.3e} m |",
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
        ("残弾の階段", [{"spatial": remaining_spatial_record(res)}]),
        ("ベルト位置と発射番号", [{"spatial": belt_shot_spatial_record(res)}]),
        ("機構段階カード", belt_launcher_stages_board()),
        ("手送りレッスン", belt_launcher_lesson_records()),
        ("観測コマ", numeric_frames(res)),
        ("有限と無限の対比", finite_vs_infinite_compare(res)),
        ("保存と遅れ", conservation_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "段階は番号付き `card-board` と手送り `guide`、残弾とベルト位置は `spatial`、"
        "有限マガジンと無限連射の主張は `compare`、保存は `bento` / `state_frames` で残す。"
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
    return f"""# 発射機ベルトの離散受入（静止投影）

[発射機を繋げて夢の無限連射マシンを作ってみた！](https://www.youtube.com/shorts/iNmowwAD5oY)
から、**静止で検査できる主張だけ**を取る。手回し不要のモータ駆動ベルト、傾斜マガジン、
逆勾配トリガ、有限弾倉。巻き戻しの散乱は詰まりゲートとして残す。
アニメーションエンジンや中割は置かない。タイトルの無限連射は、空倉後に fired が
magazine で止まることで否定する。

この原稿は段階を番号付きカードと手送りコマ、残弾の階段とベルト位置を `spatial`、
有限と無限を `compare` で残す。

## 数値受け入れ

閉形式の正本は SSIS `belt_launcher_reference`（1 発の飛距離は `spring_launch_reference`）。
fired + remaining = magazine、隣り合う発射の遅れ T、空倉後の追加発射 0、
急な送りの詰まりで fired が増えないことを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| マガジン容量 | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。実機のモータ曲線や弾の空気抵抗は扱わない。

## 計算条件

- マガジン: 12（ショートの有限レール。SSIS 既定 30 も有限）
- ω = 2 rad/s、pitch = 0.032 m、sprocket r = 0.016 m → T = 1 s
- 送り角 32°、許容 40°。詰まり例は 55°（等号は詰まらない）
- 格子 dt = 0.1 s。観測は既存格子点のみ。空倉後 2 s まで保持

### 機構の段階

{steps}

[計算コード](../fluidlib/belt_launcher_sim.py)

## 再現手順

[GIF不要の原稿](belt-launcher-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.belt_launcher --rich-markdown > docs/belt-launcher-rich.md
python -m scripts.belt_launcher
python -m unittest discover -s tests -p 'test_belt_launcher.py'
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
