"""Publish still-projection docs for Symbolic Syntax (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.symbolic_syntax_guide import (
    SYMBOLIC_SYNTAX_STEPS,
    energy_compare,
    nucleon_charge_compare,
    numeric_frames,
    symbolic_syntax_lesson_records,
    symbolic_syntax_stages_board,
)
from fluidlib.symbolic_syntax_sim import (
    higgs_spatial_record,
    simulate_symbolic_syntax,
    wave_spatial_record,
)

DOC = Path(__file__).resolve().parents[1] / "docs/symbolic-syntax.md"
RICH = DOC.with_name("symbolic-syntax-rich.md")


def observations():
    return simulate_symbolic_syntax(sample_count=8, path_samples=64)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| カタログ記号数 | {res['catalog_count']} |",
        f"| 陽子電荷誤差 |Q_p−1| | {_display_error(res['proton_charge_error'])} |",
        f"| 中性子電荷誤差 |Q_n| | {_display_error(res['neutron_charge_error'])} |",
        f"| |λk − 2π| 最大 | {_display_error(res['max_lambda_k_residual'])} |",
        f"| |L − (T−V)| 最大 | {_display_error(res['max_lagrangian_error'])} |",
        f"| |H − (T+V)| 最大 | {_display_error(res['max_hamiltonian_error'])} |",
        f"| c = 1/√(μ₀ε₀) | {res['c_mps']:.6e} m/s |",
        f"| |c − 299792458| | {_display_error(res['c_error'])} |",
        f"| Higgs VEV 残差 | {_display_error(res['higgs_vev_residual'])} |",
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
        ("波数の空間図", [{"spatial": wave_spatial_record(res, series_index=0)}]),
        ("Higgs ポテンシャル", [{"spatial": higgs_spatial_record(res)}]),
        ("十記号カード", symbolic_syntax_stages_board()),
        ("手送りレッスン", symbolic_syntax_lesson_records()),
        ("観測コマ", numeric_frames(res)),
        ("核子電荷の対比", nucleon_charge_compare(res)),
        ("L と H の対比", energy_compare(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "十記号は番号付き `card-board` と手送り `guide`、λ の断面と Higgs 曲線は `spatial`、"
        "電荷と L/H は `compare` で残す。GIF 系列や再生ループは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in SYMBOLIC_SYNTAX_STEPS.items()
    )
    return f"""# The Symbolic Syntax（静止投影）

Matheorems の [The Symbolic Syntax](https://x.com/matheorems/status/2133667046760349793) リールから、
十の物理記号（L, g, H, γ, ε₀, W/Z, μ₀, u/d, k, Higgs）の**静止で検査できる主張だけ**を取る。
アニメーションエンジンや中割は置かない。

この原稿は段階を番号付きカードと手送りコマ、λ の断面と Higgs 曲線を `spatial`、
陽子/中性子の電荷と L/H を `compare` で残す。

## 数値受け入れ

閉形式の正本は SSIS `symbolic_syntax_reference`（光子の c は Maxwell 正本へ委譲）。
陽子 uud=+1・中性子 udd=0、格子点上の λk=2π、標本 (T,V) での L/H、
c≈299792458 m/s、Mexican-hat の VEV 残差を確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| カタログ記号数 | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。QCD の質量生成や動的対称性の破れは扱わない。

## 計算条件

- 既定波長: 4×10⁻⁷ m、8×10⁻⁷ m、3×10⁻² m（各 2λ を 64 分割、観測は既存格子点のみ）
- Higgs: μ²=1、λ=1 → VEV=1（V(φ)=−½μ²φ²+¼λφ⁴）
- エネルギー標本: (T,V) ∈ {{(1,0),(0.5,0.5),(0,1),(2,1)}}

### 十記号の段階

{steps}

[計算コード](../fluidlib/symbolic_syntax_sim.py)

## 再現手順

[GIF不要の原稿](symbolic-syntax-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.symbolic_syntax --rich-markdown > docs/symbolic-syntax-rich.md
python -m scripts.symbolic_syntax
python -m unittest discover -s tests -p 'test_symbolic_syntax.py'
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
