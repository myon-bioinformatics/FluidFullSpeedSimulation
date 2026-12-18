"""Publish still-projection docs for Klein-Gordon packets (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.klein_gordon_packet_guide import (
    KG_STEPS,
    history_frames,
    kg_lesson_records,
    kg_stages_board,
    mass_compare,
    numeric_frames,
    residual_bento,
)
from fluidlib.klein_gordon_packet_sim import (
    compare_massless_vs_massive,
    packet_spatial_record,
)

DOC = Path(__file__).resolve().parents[1] / "docs/klein-gordon-packet.md"
RICH = DOC.with_name("klein-gordon-packet-rich.md")


def observations():
    return compare_massless_vs_massive(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    massive = res["massive"]
    massless = res["massless"]
    tweet = res["tweet"]
    return [
        f"| ツイート例 v_g/c | {tweet['group_over_c']:.6f} |",
        f"| ツイート例 v_p/c | {tweet['phase_over_c']:.6f} |",
        f"| |v_p·v_g − c²|（m>0） | {_display_error(massive['product_error'])} |",
        f"| |⟨v⟩ − v_g|（m>0） | {massive['group_speed_error']:.3e} |",
        f"| |⟨v⟩ − v_g|（m=0） | {massless['group_speed_error']:.3e} |",
        f"| 幅の増加（m>0） | {massive['width_growth']:.3e} |",
        f"| 幅の増加（m=0） | {massless['width_growth']:.3e} |",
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
    spatial = packet_spatial_record(res["massive"])
    blocks = [
        ("空間図（m>0）", [{"spatial": spatial}]),
        ("つくりかた", kg_stages_board()),
        ("手送りレッスン", kg_lesson_records()),
        ("m=0 vs m>0", mass_compare(res)),
        ("観測コマ", numeric_frames(res)),
        ("残差 bento", residual_bento(res)),
        ("標本コマ", history_frames(res["massive"])),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "導出は番号付き `card-board` と手送り `guide`、質量の差は `compare`、"
        "残差は `bento` と `state_frames`。波束の中割りや再生ループは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in KG_STEPS.items()
    )
    return f"""# Klein-Gordon 波束（静止投影）

相対論的自由場の分散関係 ω² = c²k² + (mc²/ℏ)² では、位相速度 v_p = ω/k と
群速度 v_g = c²k/ω が v_p·v_g = c² を満たす。質量ありの波束は広がり、
質量なしは光円錐上で形が保たれる（[@matheorems の例](https://x.com/matheorems/status/2133697245862088904)）。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマ、
強度断面は `spatial` の折れ線で残す。

## 数値受け入れ

物理の閉じた式は SSIS `klein_gordon_reference`。数学命題は Aoi。
FFSS はスペクトル位相進化の離散受入と静止投影のみ。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| ツイート例 v_g/c | 0.707107 |
<!-- /errors -->

差は離散格子の丸めであり、連続極限の証明ではない。フル PDE ソルバは置かない。

## 計算条件

- 自然単位 c = ℏ = 1
- m>0: k₀ = μ = m c / ℏ（ツイート例）、σ_k = 0.2、t ∈ [0, 10]
- m=0: k₀ = 1、同じ格子
- 観測は既存 (x, t) 格子点のみ

### 導出の段階

{steps}

[計算コード](../fluidlib/klein_gordon_packet_sim.py)

## 再現手順

[GIF不要の原稿](klein-gordon-packet-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.klein_gordon_packet --rich-markdown > docs/klein-gordon-packet-rich.md
python -m scripts.klein_gordon_packet
python -m unittest discover -s tests -p 'test_klein_gordon_packet.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
    mode.add_argument("--write", action="store_true", help=f"Write {DOC}")
    args = parser.parse_args(argv)
    res = observations()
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
    if args.write or args.init:
        DOC.write_text(text, encoding="utf-8")
        print(f"wrote {DOC}")
    else:
        DOC.write_text(text, encoding="utf-8")
        print(f"wrote {DOC}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
