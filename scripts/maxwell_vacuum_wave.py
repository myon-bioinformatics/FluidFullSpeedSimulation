"""Publish still-projection docs for vacuum Maxwell → c (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.maxwell_vacuum_wave_guide import (
    MAXWELL_C_STEPS,
    maxwell_c_lesson_records,
    maxwell_c_stages_board,
    numeric_frames,
    wavelength_compare,
)
from fluidlib.maxwell_vacuum_wave_sim import (
    MU0,
    EPS0,
    em_wave_spatial_record,
    simulate_maxwell_vacuum_wave,
    vacuum_light_speed,
)

DOC = Path(__file__).resolve().parents[1] / "docs/maxwell-vacuum-wave.md"


def observations():
    return simulate_maxwell_vacuum_wave(sample_count=8, path_samples=64)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| c = 1/√(μ₀ε₀) | {res['c_mps']:.6e} m/s |",
        f"| 位相速度の |v−c| 最大 | {_display_error(res['max_phase_speed_error'])} |",
        f"| |E/B − c|/c 最大 | {_display_error(res['max_e_over_b_error'])} |",
        f"| |E − cB| 最大（同位相） | {_display_error(res['max_phase_mismatch'])} |",
        f"| 波長数 | {res['wavelength_count']} |",
    ]


def report(source: str, res: dict) -> str:
    start, end = "<!-- errors -->", "<!-- /errors -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    header = "| 検査 | 値 |\n|:---|---:|"
    body = "\n".join([header, *table_rows(res)])
    return before + start + "\n" + body + "\n" + end + after


def rich_markdown(res: dict, *, toon) -> str:
    base, reproduction = report(template(), res).split("## 再現手順", 1)
    text = base.rstrip() + "\n"
    spatial = em_wave_spatial_record(res, series_index=0)
    blocks = [
        ("空間図", [{"spatial": spatial}]),
        ("つくりかた", maxwell_c_stages_board()),
        ("手送りレッスン", maxwell_c_lesson_records()),
        ("観測コマ", numeric_frames(res)),
        ("波長対比", wavelength_compare(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "導出は番号付き `card-board` と手送り `guide`、E/B の断面は `spatial`、"
        "波長の差は `compare` で残す。波の中割りや Maxwell solver の再生ループは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n\n## 再現手順" + reproduction


def template() -> str:
    c = vacuum_light_speed()
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in MAXWELL_C_STEPS.items()
    )
    return f"""# 光速は電磁気から出る（静止投影）

真空では変化する B が E を巻き（Faraday）、変化する E が B を巻く（Ampère–Maxwell）。
片方の回転に他方を代入し ∇·E = 0 を使うと、電場は波動方程式
∇²E = μ₀ε₀ ∂²E/∂t² に従う。波の速さは c = 1/√(μ₀ε₀) であり、波長によらない。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマ、
E/B の断面は `spatial` の折れ線で残す。

## 数値受け入れ

SSIS 正本の真空定数（μ₀ = {MU0}、ε₀ = {EPS0}）で
c = 1/√(μ₀ε₀) ≈ {c:.6e} m/s を取る。複数波長の平面波標本で位相速度と
|E|/|B| = c、E と B の同位相を確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| c = 1/√(μ₀ε₀) | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。媒質中の分散や導波路は扱わない。

## 計算条件

- μ₀ = {MU0}、ε₀ = {EPS0}
- 既定波長: 4×10⁻⁷ m、8×10⁻⁷ m、3×10⁻² m
- 各波長で経路長 2λ を 64 分割し、観測は既存格子点のみ

### 導出の段階

{steps}

[計算コード](../fluidlib/maxwell_vacuum_wave_sim.py)

### 過去の観測と定数の更新

2026-12-18 の初版では歴史的 SI 対 μ₀ = 1.2566370614359173e-06（4π×10⁻⁷）、
ε₀ = 8.854187817e-12 を使用し、計算値は約 299792458.0105029 m/s（表示 299792458.011 m/s）だった。
[初版の説明と条件](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/675b263bfc8a5ce004dd716a47ff96375ca2e4e9/docs/maxwell-vacuum-wave.md) と
[初版の全 TOON 観測値](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/675b263bfc8a5ce004dd716a47ff96375ca2e4e9/docs/maxwell-vacuum-wave-rich.md) は固定コミットを原本とする。
[SSIS 正本への移行](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/commit/dcc254ac9b985339894da7b5218f06c95a7034c4) の直後の定数での計算値は約 299792458.0000065 m/s（表示 299792458.0 m/s）。
この移行時の旧観測との差は `spatial` の `c·B_z` の 20 点の丸めと、観測コマ 3 件・波長対比 2 件の速度表示である。
新しい観測を旧版の実測値として扱わず、過去の値は上記の固定原本で確認する。

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.maxwell_vacuum_wave
python -m unittest discover -s tests -p 'test_maxwell_vacuum_wave.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rich-markdown", action="store_true",
                        help="Write the canonical Markdown+TOON to stdout instead of the document")
    args = parser.parse_args(argv)
    import toon_format as toon

    document = rich_markdown(observations(), toon=toon)
    if args.rich_markdown:
        print(document, end="")
    else:
        DOC.write_text(document, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
