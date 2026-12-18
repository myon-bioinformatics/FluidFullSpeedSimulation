"""Publish still-projection docs for 6DOF rigid-body Translation | Rotation | Combined."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from fluidlib.rigid_body_6dof_guide import (
    SIXDOF_STEPS,
    independent_spatial_panels,
    mode_layout_compare,
    mode_mask_state_frames,
    plotly_timeline_payload,
    pose_state_frames,
    residual_bento,
    residual_summary,
    sixdof_lesson_records,
    sixdof_stages_board,
)
from fluidlib.rigid_body_6dof_sim import simulate_rigid_body_6dof

DOC = Path(__file__).resolve().parents[1] / "docs/rigid-body-6dof.md"
RICH = DOC.with_name("rigid-body-6dof-rich.md")
PLOTLY_JSON = DOC.with_name("rigid-body-6dof-plotly.json")


def observations():
    return simulate_rigid_body_6dof(sample_count=5)


def _display_error(value: float) -> str:
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def table_rows(res: dict) -> list[str]:
    return [
        f"| max |RᵀR−I|, |det R − 1| | {_display_error(res['max_orthonormal_residual'])} |",
        f"| mode mask 誤差 | {_display_error(res['mode_mask_error'])} |",
        f"| 離散合成残差 | {_display_error(res['composition']['max_orthonormal_residual'])} |",
        f"| 標本数 | {res['samples']} |",
        f"| DOF | {res['dof']} |",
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
        ("独立描写（Translation / Rotation / Combined）", independent_spatial_panels(res)),
        ("つくりかた", sixdof_stages_board()),
        ("手送りレッスン", sixdof_lesson_records()),
        ("三パネルの layout compare", mode_layout_compare(res)),
        ("6DOF 標本", pose_state_frames(res)),
        ("同一時刻の三モード", mode_mask_state_frames(res)),
        ("残差 bento", residual_bento(res)),
    ]

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [text, "## 静止投影（アニメーションなし）\n"]
    parts.append(
        "並進・回転・合成は独立の `spatial` / `card-board`。"
        "段階は手送り `guide`、同一時刻の三モードは `tabs`。"
        "3D 飛行機シルエットは Plotly 図形 JSON のみ（MAKIMONO `plotly` に渡す）。"
        "theme: auto は Pages 側。\n"
    )
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(fence(record) for record in records)
        parts.append("")
    parts.append("### 3D 三パネル（MAKIMONO plotly）\n")
    parts.append(
        "図形ペイロードは `docs/rigid-body-6dof-plotly.json`。"
        "ブラウザでは巻物の `plotly` を build して `newPlot` に渡す。\n"
    )
    parts.append(
        "```json\n"
        + json.dumps(plotly_timeline_payload(res)["makimono"], ensure_ascii=False, indent=2)
        + "\n```\n"
    )
    return "\n".join(parts).rstrip() + "\n"


def template() -> str:
    steps = "\n".join(
        f"- **{label}**: " + " / ".join(body)
        for label, body in SIXDOF_STEPS.items()
    )
    return f"""# 剛体 6DOF（並進 | 回転 | 合成・静止投影）

空間を動く剛体は独立な動き方がちょうど 6 つある。本体軸の並進
（surge / sway / heave）と、同じ軸まわりの回転（roll / pitch / yaw）。
三パネルは Translation、Rotation、Translation+Rotation を同期した静止図で並べる。

数学命題（DOF・SO(3)/SE(3)）の正本は Aoi。Euler 方程式・運動エネルギー・角速度写像の
閉形式は SciSeqInfSuites。FFSS は離散標本の受入と静止投影、および 3D 用 Plotly 図形 JSON。

着想: [@mathemetica 6DOF](https://x.com/mathemetica/status/2133888977421910273)。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| max |RᵀR−I|, |det R − 1| | |
<!-- /errors -->

差は浮動小数の丸めであり、連続極限の証明ではない。再生ループや自作 WebGL は置かない。

## 計算条件

- 6 パラメータ: surge, sway, heave, roll, pitch, yaw（本体フレーム）
- 姿勢: R = Rz(yaw) Ry(pitch) Rx(roll)、離散左合成でも SO(3) 残差を受入
- モード: translation（R=I）/ rotation（p=0）/ combined
- 観測は既存の手送り格子点のみ（既定 5 点）

### 導出の段階

{steps}

[計算コード](../fluidlib/rigid_body_6dof_sim.py)

## 3D 三パネル（巻物 plotly）

自作の 3D タイムラインエンジンは置かない。図形は Plotly schema の `scatter3d` で出し、
[MAKIMONO の登録モジュール `plotly`](https://github.com/myon-bioinformatics/MAKIMONO/blob/main/docs/browser-modules.md) に渡す。

```sh
# MAKIMONO 側で plotly を build したうえで newPlot(root, data, layout)
python -m scripts.rigid_body_6dof --plotly-json
```

生成物: [rigid-body-6dof-plotly.json](rigid-body-6dof-plotly.json)

## 再現手順

[GIF不要の原稿](rigid-body-6dof-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rigid_body_6dof --rich-markdown > docs/rigid-body-6dof-rich.md
python -m scripts.rigid_body_6dof
python -m unittest discover -s tests -p 'test_rigid_body_6dof.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
    mode.add_argument("--write", action="store_true", help=f"Write {DOC}")
    mode.add_argument("--plotly-json", action="store_true", help=f"Write {PLOTLY_JSON} only")
    args = parser.parse_args(argv)
    res = observations()
    figure = plotly_timeline_payload(res)
    if args.plotly_json:
        PLOTLY_JSON.write_text(json.dumps(figure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {PLOTLY_JSON}")
        return 0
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
    DOC.write_text(text, encoding="utf-8")
    PLOTLY_JSON.write_text(json.dumps(figure, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {DOC}")
    print(f"wrote {PLOTLY_JSON}")
    _ = residual_summary(res)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
