"""Publish still-projection docs for Gor'kov acoustic-trap acceptance."""
from __future__ import annotations

from pathlib import Path

from fluidlib.gorkov_acoustic_trap_guide import (
    trap_compare,
    trap_lesson_records,
    trap_numeric_frames,
    trap_stages_board,
)
from fluidlib.gorkov_acoustic_trap_sim import simulate_gorkov_trap_axis
from fluidlib.timeline import rich_doc_main, still_projection

DOC = Path(__file__).resolve().parents[1] / "docs/gorkov-acoustic-trap.md"


def observations():
    return simulate_gorkov_trap_axis()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", trap_lesson_records()),
        ("つくりかた", trap_stages_board()),
        ("数値コマ", trap_numeric_frames(result)),
        ("比較", trap_compare(result)),
    ]

    base, reproduction = template(result).split("## 再現手順", 1)
    return still_projection(base.rstrip() + "\n", blocks, toon=toon) + "\n## 再現手順" + reproduction


def template(result=None) -> str:
    if result is None:
        result = observations()
    return f"""# 音響トラクタービームの離散受入（静止投影）

定在超音波の Gor'kov ポテンシャルを軸上で標本し、圧力ノード罠が極小で復元力を持つことを受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 波長 λ | {result['wavelength_m']:.6e} m |
| 罠 z/λ | {result['trap_z_m'] / result['wavelength_m']:.6f} |
| 罠での \\|F\\| | {result['trap_force_abs_n']:.6e} N |
| 復元積 | {result['restoring_product']:.6e} N·m |
| 曲率（U の 2 階差分） | {result['curvature_at_trap']:.6e} J |

[計算コード](../fluidlib/gorkov_acoustic_trap_sim.py)

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gorkov_acoustic_trap
python -m unittest discover -s tests -p 'test_gorkov_acoustic_trap.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
"""


if __name__ == "__main__":
    import toon_format as toon

    raise SystemExit(rich_doc_main(DOC, lambda: rich_markdown(toon=toon), __doc__))
