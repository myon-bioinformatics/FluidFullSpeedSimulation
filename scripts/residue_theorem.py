"""Publish still-projection docs for the residue theorem (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.residue_theorem_sim import (
    DEFAULT_POLES,
    DEFAULT_RESIDUES,
    contour_spatial_record,
    simulate_residue_theorem,
)
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    state_frames_records,
)

DOC = Path(__file__).resolve().parents[1] / "docs/residue-theorem.md"
RICH = DOC.with_name("residue-theorem-rich.md")


def observations():
    return simulate_residue_theorem(contour_samples=512, sample_count=8)


def stages_board():
    """Numbered construction poster matching the teaching beats (still cards)."""
    cards = (
        {
            "id": "map",
            "title": "ℂ→ℂ",
            "badge": "写像",
            "lines": ["f: ℂ → ℂ", "例 f(z)=z²", {"text": "実部・虚部に分ける", "tone": "tip"}],
        },
        {
            "id": "diff",
            "title": "全微分",
            "badge": "2×2",
            "lines": ["Df_z は実行列", "u_x u_y / v_x v_y", {"text": "実2次元の線形写像", "tone": "tip"}],
        },
        {
            "id": "cmult",
            "title": "複素微分",
            "badge": "掛け算",
            "lines": ["回転と拡大・縮小", "行列 [[a,-b],[b,a]]", {"text": "複素掛け算で表す", "tone": "tip"}],
        },
        {
            "id": "cr",
            "title": "コーシー・リーマン",
            "badge": "条件",
            "lines": ["u_x = v_y", "u_y = −v_x", {"text": "正則の実表示", "tone": "tip"}],
        },
        {
            "id": "cauchy",
            "title": "積分定理",
            "badge": "0",
            "badge_tone": "success",
            "lines": ["dω=0 なら閉路積分0", "ストークス経由", {"text": "内部が正則なとき", "tone": "tip"}],
        },
        {
            "id": "pole",
            "title": "孤立特異点",
            "badge": "穴",
            "badge_tone": "warning",
            "lines": ["内部に極を置く", "C と C_ε の積分が等しい", {"text": "縮めても値は残る", "tone": "tip"}],
        },
        {
            "id": "laurent",
            "title": "ローラン",
            "badge": "c₋₁",
            "lines": ["項ごとに積分", "n≠−1 → 0", {"text": "n=−1 → 2πi·Res", "tone": "tip"}],
        },
        {
            "id": "sum",
            "title": "留数定理",
            "badge": "完成",
            "badge_tone": "success",
            "lines": ["∮_C f = 2πi Σ Res", "内部の留数を全部足す", {"text": "向きは正の向き", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="留数定理のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        legend=(
            {"key": "ok", "label": "正則側", "tone": "success", "mark": "○"},
            {"key": "sing", "label": "特異側", "tone": "warning", "mark": "×"},
        ),
        groups=(
            {"label": "正則まで", "ids": ("map", "diff", "cmult", "cr", "cauchy")},
            {"label": "特異点から", "ids": ("pole", "laurent", "sum")},
        ),
        caption="動画の段階を静止カードに並べた。遷移アニメや進捗バーは書かない。",
        tags=("複素関数論", "留数"),
    )


def numeric_frames(res: dict):
    """Guide frames: holomorphic / single pole / multi-pole (shared metrics)."""
    states = {
        "正則 z²": {
            "∫ 実部": round(res["holomorphic_integral_re"], 6),
            "∫ 虚部": round(res["holomorphic_integral_im"], 6),
            "目標との差": round(res["holomorphic_integral_abs"], 6),
        },
        "1/z": {
            "∫ 実部": round(res["one_over_z_integral_re"], 6),
            "∫ 虚部": round(res["one_over_z_integral_im"], 6),
            "目標との差": round(res["one_over_z_error"], 6),
        },
        "複数極": {
            "∫ 実部": round(res["multi_pole_integral_re"], 6),
            "∫ 虚部": round(res["multi_pole_integral_im"], 6),
            "目標との差": round(res["residue_theorem_error"], 6),
        },
        "ローラン n≠−1": {
            "∫ 実部": round(0.0, 6),
            "∫ 虚部": round(0.0, 6),
            "目標との差": round(res["max_laurent_non_residue_error"], 6),
        },
    }
    return state_frames_records(
        states,
        title="円周積分の観測",
        unit="",
        guide=True,
        body="checklist",
    )


def theorem_compare(res: dict):
    return compare_records(
        title="コーシーの積分定理と留数定理",
        caption="同じ閉路でも、内部が正則か特異点があるかで値が分かれる。",
        left={
            "label": "内部が正則",
            "tone": "success",
            "verdict": "∫ = 0",
            "metrics": {"|∫ f dz|": round(res["holomorphic_integral_abs"], 9)},
        },
        right={
            "label": "内部に極",
            "tone": "warning",
            "verdict": "∫ = 2πi Σ Res",
            "metrics": {"|∫ − 2πi Σ Res|": round(res["residue_theorem_error"], 9)},
        },
    )


def _display_error(value: float) -> str:
    # Avoid publishing platform-specific roundoff as significant digits.
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 正則 z² の |∫| | {_display_error(res['holomorphic_integral_abs'])} |",
        f"| 1/z の |∫ − 2πi| | {_display_error(res['one_over_z_error'])} |",
        f"| 複数極の |∫ − 2πi Σ Res| | {_display_error(res['residue_theorem_error'])} |",
        f"| ローラン n≠−1 の最大誤差 | {_display_error(res['max_laurent_non_residue_error'])} |",
        f"| ローラン n=−1 の誤差 | {_display_error(res['laurent_residue_error'])} |",
        f"| コーシー・リーマン残差 (z²) | {res['cauchy_riemann_residual']:.3e} |",
    ]


def report(source: str, res: dict) -> str:
    start, end = "<!-- errors -->", "<!-- /errors -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    header = "| 検査 | 値 |\n|:---|---:|"
    body = "\n".join([header, *table_rows(res)])
    poles = ", ".join(
        f"a{i + 1}=({p[0]:+.2f}{p[1]:+.2f}i), Res={r:g}"
        for i, (p, r) in enumerate(zip(res["poles"], res["residues"], strict=True))
    )
    text = before + start + "\n" + body + "\n" + end + after
    marker = "<!-- poles -->"
    if marker in text:
        p0, p1 = text.split(marker, 1)
        _, p2 = p1.split("<!-- /poles -->", 1)
        text = f"{p0}{marker}\n{poles}\n<!-- /poles -->{p2}"
    return text


def rich_markdown(source: str, res: dict, *, toon) -> str:
    """Asset-free Markdown + TOON stills (spatial, card-board, frames, compare)."""
    text = report(source, res).split("## 再現手順", 1)[0].rstrip() + "\n"
    spatial = contour_spatial_record(poles=DEFAULT_POLES)
    blocks = [
        ("空間図", [{"spatial": spatial}]),
        ("つくりかた", stages_board()),
        ("観測コマ", numeric_frames(res)),
        ("対比", theorem_compare(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "閉路と極は `spatial`、導出の段階は番号付き `card-board`、"
        "円周積分の値は手送り `guide` コマ、正則／特異の差は `compare` で残す。"
        "進捗バーや中割りは書かない。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    poles = ", ".join(
        f"a{i + 1}=({z.real:+.2f}{z.imag:+.2f}i), Res={r:g}"
        for i, (z, r) in enumerate(zip(DEFAULT_POLES, DEFAULT_RESIDUES, strict=True))
    )
    return f"""# 留数定理のつくりかた（静止投影）

複素関数を実部と虚部に分け、全微分が複素掛け算になることを要求するとコーシー・リーマン方程式が出る。
内部が正則なら閉路積分は 0（コーシーの積分定理）。孤立特異点を入れるとローラン係数 c₋₁ だけが残り、それが留数である。内部の留数を足すと留数定理になる。

この原稿はアニメーションを再生しない。段階は番号付きカード、積分値は手送りコマ、閉路は `spatial` の折れ線で残す。

## 数値受け入れ

単位円（正の向き）上で角度中点則の円周積分を取る。標本数は 512。
複数極の積分は節点を極の側へ寄せる（円板の自己同型 u=(w+b)/(1+b̄w)、b は 0 と極の双曲中点）。積分そのものは数値の中点和のままで、固定中点則の値も並べて残す。既定の極では b=0 が最良なので固定則と同じ値になる。極が閉路に近い（|a|=0.99 など）ときは標本数を収束率から上限つきで選ぶ（`contour_samples=None`）。

<!-- poles -->
{poles}
<!-- /poles -->

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 正則 z² の |∫| | 0 |
<!-- /errors -->

差は離散化誤差であり、連続極限の証明ではない。極が閉路の外にある場合や、非孤立特異点は扱わない。

## 計算条件

- 正則例: f(z)=z²（コーシー・リーマン残差は解析ヤコビアンで 0）
- 単極: f(z)=1/z → 目標 2πi
- 複数極: f(z)=Σ Res_k/(z−a_k) → 目標 2πi Σ Res_k
- ローラン: ∮ zⁿ dz は n=−1 のときだけ 2πi、それ以外は 0

[計算コード](../fluidlib/residue_theorem_sim.py)

## 再現手順

[GIF不要の原稿](residue-theorem-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.residue_theorem --rich-markdown > docs/residue-theorem-rich.md
python -m scripts.residue_theorem
python -m unittest discover -s tests -p 'test_residue_theorem.py'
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
