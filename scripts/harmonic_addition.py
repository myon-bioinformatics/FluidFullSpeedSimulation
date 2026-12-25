"""Publish still-projection docs for harmonic addition (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.harmonic_addition_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.harmonic_addition_sim import simulate_harmonic_addition

DOC = Path(__file__).resolve().parents[1] / "docs/harmonic-addition.md"


def observations():
    return simulate_harmonic_addition()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 和の山 | {res['peak']:.12g} |",
        f"| 山の角 | {res['peak_angle_deg']:.12g} 度 |",
        f"| 山が √2 か | {str(res['peak_is_root_two']).lower()} |",
        f"| 3 と 4 の山 | {res['weighted_peak']:.12g} |",
        f"| 3 と 4 の山の角（標本） | {res['weighted_peak_angle_deg']:.12g} 度 |",
        f"| 3 と 4 の山が 5 か | {str(res['weighted_is_five']).lower()} |",
        f"| 周期違いの隔たり | {res['mixed_gap']:.12g} |",
        f"| 打ち消しの残り | {res['residual_peak_pa']:.12g} |",
        f"| 打ち消し OK | {str(res['cancellation_ok']).lower()} |",
        f"| アニメーションしたか | {str(res['animation_played']).lower()} |",
    ]


def report(source: str, res: dict) -> str:
    start, end = "<!-- errors -->", "<!-- /errors -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    header = "| 検査 | 値 |\n|:---|---:|"
    body = "\n".join([header, *table_rows(res)])
    return before + start + "\n" + body + "\n" + end + after


def document(res: dict) -> str:
    steps = "\n".join(f"- **{label}**: " + " / ".join(body) for label, body in LESSON_STEPS.items())
    frames = numeric_frames(res)
    lesson = lesson_records()
    paired = compare(res)
    rows = "\n".join(table_rows(res))
    return f"""# サインとコサインの合成（静止投影）

ショート [サインとコサインを足すと、なんで1つの波になる？](https://youtube.com/shorts/0EHdSFsaf38)
から、静止で検査できる主張だけを取る。観覧車は再生しない。
合成の恒等式は Aoi `research/harmonic-addition`。
純音の打ち消しは SSIS `tone_cancellation_reference`。
音の周波数と振幅は模型で、動画の測定ではない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

## 計算条件

- 観覧車は 1 周を {res['samples']} 標本する
- 純音は 1 周期を {res['tone_samples']} 標本し、半周ずらして足す

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}
対比: {paired[0]['compare']['title']}

[計算コード](../fluidlib/harmonic_addition_sim.py)

## 再現手順

```sh
python -m scripts.harmonic_addition
python -m unittest discover -s tests -p 'test_harmonic_addition.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
