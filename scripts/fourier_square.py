"""Publish still-projection docs for the square wave and heat modes (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.fourier_square_guide import LESSON_STEPS, fourier_lesson_records, fourier_state_frames
from fluidlib.fourier_square_sim import simulate_fourier_square

DOC = Path(__file__).resolve().parents[1] / "docs/fourier-square.md"


def observations():
    return simulate_fourier_square()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 1 項の中央 | {res['partials'][0]['midpoint']:.12g} |",
        f"| 40 項の中央 | {res['forty_term_midpoint']:.12g} |",
        f"| モード 1 の差分ピーク | {res['mode1_peak']:.12g} |",
        f"| モード 1 の閉形式 | {res['mode1_closed']:.12g} |",
        f"| モード 1 の差 | {res['mode1_error']:.12g} |",
        f"| モード 2 の差分ピーク | {res['mode2_peak']:.12g} |",
        f"| モード 2 の閉形式 | {res['mode2_closed']:.12g} |",
        f"| モード 2 の差 | {res['mode2_error']:.12g} |",
        f"| モード 2 の方が小さいか | {str(res['mode2_smaller']).lower()} |",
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
    frames = fourier_state_frames(res)
    lesson = fourier_lesson_records()
    rows = "\n".join(table_rows(res))
    return f"""# 方形波と熱モード（静止投影）

投稿 [Fourier の熱伝導](https://x.com/Rainmaker1973/status/2134910492099453125)
から、静止で検査できる主張だけを取る。動画は方形波を奇数次で足す。
同じ正弦モードが棒の熱方程式を解き、モード 2 はモード 1 より速く減る。
円の回転は再生しない。熱の差分は既存 `heat_diffusion_1d_sim`。
閉形式の正本は SSIS `heat_diffusion_1d_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

差は既存の陽的差分の離散化である。

## 計算条件

- 方形波の部分和は 1, 2, 4, 8, 40 項
- 熱は長さ 1、拡散率 1e-4、時刻 20、400 ステップ

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}

[計算コード](../fluidlib/fourier_square_sim.py)

## 再現手順

```sh
python -m scripts.fourier_square
python -m unittest discover -s tests -p 'test_fourier_square.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
