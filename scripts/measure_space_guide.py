"""Publish the still measure-space lesson as Markdown + TOON frames."""
import argparse
import json
from pathlib import Path

from fluidlib.measure_space_guide import (
    MEASURE_SPACE_STEPS,
    OUTER_MEASURE_STEP,
    measure_space_guide_records,
    outer_measure_lines,
)
from fluidlib.timeline import toon_fence

DOC = Path(__file__).resolve().parents[1] / "docs/measure-space-guide.md"

LEAD = """# 測度空間をつくる（静止ガイド）

> **数学命題の正本は [Aoi `research/measure-space`](https://github.com/myon-bioinformatics/Aoi/tree/main/research/measure-space)。** FFSS ではレッスンを拡げない（静止ガイドの名残のみ）。

素朴な測度から測度空間 `(X, F, μ)` までを、手送りの `guide` コマで残す。
アニメのステップカルーセルは使わない。

## 外測度は上から

外測度は被覆の合計の下限（inf）で決まる。被覆は常に集合を含むので、評価は**上から**である。
「下から」と書いてある説明は誤りで、被覆和の最良上界が外測度になる。

"""


def markdown(*, toon=None) -> str:
    """Compose the lesson doc. Optional TOON fence uses ``toon.dumps`` when given."""
    lines = [LEAD.rstrip(), "", "## 手送りコマ", ""]
    for label, body in MEASURE_SPACE_STEPS.items():
        lines.append(f"### {label}")
        lines.append("")
        for item in body:
            lines.append(f"- {item}")
        lines.append("")
    lines.append("### 外測度コマの固定文言")
    lines.append("")
    for item in outer_measure_lines():
        lines.append(f"- {item}")
    lines.append("")
    lines.append(f"`{OUTER_MEASURE_STEP}` の本文に「下から」は置かない。")
    lines.append("")
    if toon is not None:
        record = measure_space_guide_records()[0]
        lines.extend(["## 静止レコード", "", toon_fence(toon, record), ""])
    lines.extend([
        "## 検証",
        "",
        "```sh",
        "python -S -m unittest discover -s tests -p 'test_measure_space_guide.py'",
        "```",
        "",
    ])
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true",
                        help="Write docs/measure-space-guide.md (JSON TOON if toon_format is absent)")
    args = parser.parse_args()
    try:
        import toon_format as toon
    except ImportError:
        toon = json
    text = markdown(toon=toon)
    if args.publish:
        DOC.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
