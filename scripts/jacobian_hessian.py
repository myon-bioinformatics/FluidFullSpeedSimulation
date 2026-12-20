"""Publish still-projection docs for Jacobian / Hessian / Newton (no animation)."""
from __future__ import annotations

import argparse
from pathlib import Path

from fluidlib.jacobian_hessian_guide import (
    LESSON_STEPS,
    jacobian_hessian_lesson_records,
    jacobian_hessian_stages_board,
    newton_frames,
    newton_vs_descent_compare,
    printed_area_compare,
    printed_pair_frames,
)
from fluidlib.jacobian_hessian_sim import (
    descent_spatial_record,
    newton_spatial_record,
    simulate_jacobian_hessian,
)

DOC = Path(__file__).resolve().parents[1] / "docs/jacobian-hessian.md"
RICH = DOC.with_name("jacobian-hessian-rich.md")


def observations():
    return simulate_jacobian_hessian()


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| 有限差分勾配の最大誤差 | {_display_error(res['grad_error'])} |",
        f"| 有限差分ヘッセの最大誤差 | {_display_error(res['hess_error'])} |",
        f"| |H − J_∇f| 最大 | {_display_error(res['hessian_vs_jacobian_error'])} |",
        f"| Newton 3 歩後の |∇f| | {_display_error(res['newton_after_three_grad_norm'])} |",
        f"| Newton 3 歩で底に近い | {str(res['newton_after_three_near_bottom']).lower()} |",
        f"| 模型始点は動画測定か | {str(res['model_start_is_video_measurement']).lower()} |",
        f"| 印刷 H と J_∇f の差 | {_display_error(res['printed_pair_error'])} |",
        f"| 印刷 det J | {res['printed_det_j']:.2f} |",
        f"| 印刷 A'/A | {res['printed_area_ratio']:.2f} |",
        f"| |det J − A'/A| | {res['printed_det_vs_area_gap']:.2f} |",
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
        ("Newton の折れ線", [{"spatial": newton_spatial_record(res)}]),
        ("Newton と勾配降下", [{"spatial": descent_spatial_record(res)}]),
        ("段階カード", jacobian_hessian_stages_board()),
        ("手送りレッスン", jacobian_hessian_lesson_records()),
        ("Newton 反復", newton_frames(res)),
        ("Newton と勾配降下の対比", newton_vs_descent_compare(res)),
        ("印刷行列の対", printed_pair_frames()),
        ("det J と A'/A", printed_area_compare()),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "段階は番号付き `card-board` と手送り `guide`、Newton と勾配降下の軌跡は `spatial`、"
        "3 歩の対比と印刷 det J / A'/A は `compare`、反復と印刷行列は `state_frames` で残す。"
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
    return f"""# ヤコビアン・ヘッセ・Newton（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の残差と静止投影だけを置く。
> Aoi `main` の `research/vector-derivatives` と `research/calculus-topics` は曲線座標と微積分の族を扱うが、
> この鉢・`H_f = J_∇f`・Newton の命題フォルダはまだ無い。名前だけの再利用はしない。

二本の短い動画から、**静止で検査できる主張だけ**を取る。
[Jacobian vs Hessian](https://x.com/codek_tv/status/2134125322476077114) と
[The Hessian is just the Jacobian of the gradient](https://x.com/matheorems/status/2134314486756728968)。
アニメーションエンジンや中割は置かない。

鉢は f(x,y)=x⁴/24 + x² − 2xy + (5/2)y²。勾配は等高線に直交する。
ヘッセは勾配のヤコビアンと同じ 2×2 である。キャプションは Newton が 3 歩で底へ着くと言うが、
動画は座標を印刷しない。模型の始点は動画の測定ではない。

ヤコビアン対ヘッセの動画は、ある一点で
H_f(p)=J_∇f(p)=[[0.11, 0.15],[0.15, 0.15]] と鞍点の固有値 −0.03・0.28 を印刷する。
印刷 det J = 0.40 と有限の A'/A = 0.45 は近いが、同じ量としては定義しない。

## 数値受け入れ

文書化した点 (1.2, 0.5) で、勾配の刻み 1e-6、ヘッセの刻み 1e-4 の中心差分を解析微分と比べる。
同じ点で H と J_∇f が許容内で一致することを見る。物理の閉形式も SSIS モジュールも置かない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 有限差分勾配の最大誤差 | 0 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。動画の未知の場 F は復元しない。

## 計算条件

- 有限差分の点: (1.2, 0.5)
- 勾配の刻み 1e-6、ヘッセの刻み 1e-4
- Newton / 勾配降下の模型始点: (1.6, 1.1)。動画の測定ではない
- 勾配降下の歩幅 α = 0.12、比較は同じ始点から 3 歩
- ヘッセ短編が印刷する鉢の行列 [[4, −2], [−2, 5]] は静止観測。点 p の座標は印刷されない

### 段階

{steps}

[計算コード](../fluidlib/jacobian_hessian_sim.py)

## 再現手順

[GIF不要の原稿](jacobian-hessian-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.jacobian_hessian --rich-markdown > docs/jacobian-hessian-rich.md
python -m scripts.jacobian_hessian
python -m unittest discover -s tests -p 'test_jacobian_hessian.py'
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
