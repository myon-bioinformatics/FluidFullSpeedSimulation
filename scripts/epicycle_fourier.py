"""Publish still-projection docs for epicycle reconstruction (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.epicycle_fourier_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.epicycle_fourier_sim import simulate_epicycle_fourier

DOC = Path(__file__).resolve().parents[1] / "docs/epicycle-fourier.md"


def observations():
    return simulate_epicycle_fourier()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 円 2 のRMS誤差 | {res['rms_two']:.12g} |",
        f"| 円 8 のRMS誤差 | {res['rms_eight']:.12g} |",
        f"| 円 32 のRMS誤差 | {res['rms_thirty_two']:.12g} |",
        f"| RMS誤差が減ったか | {str(res['error_falls']).lower()} |",
        f"| 会合周期 | {res['synodic_years']:.12g} 年 |",
        f"| 逆行の標本 | {res['retrograde_samples']} |",
        f"| 衝の経度差 | {res['opposition_step_rad']:.12g} |",
        f"| 衝が逆行か | {str(res['opposition_retrograde']).lower()} |",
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
    return f"""# 周転円と星の再現（静止投影）

ショート [天動説の"理にかなっている"点](https://youtube.com/shorts/Rk6ZtzFEV0g)
から、静止で検査できる主張だけを取る。動画は星形を等速円運動の和で描き、
円を足すほど再現が上がる。円の回転は再生しない。
フーリエの恒等式は Aoi `research/epicycle-fourier`。
二つの円の閉形式は SSIS `geocentric_epicycle_reference`。
火星の数字は円軌道の模型で、暦ではない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

## 計算条件

- 星は 256 標本。係数の大きい順に円を 2、8、32 個足す。値は二乗平均平方根誤差（RMS）であり、二乗平均そのものではない。
- 火星と地球は円軌道。会合周期を {res['mars_samples']} 標本する

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}
対比: {paired[0]['compare']['title']}

[計算コード](../fluidlib/epicycle_fourier_sim.py)

## 再現手順

```sh
python -m scripts.epicycle_fourier
python -m unittest discover -s tests -p 'test_epicycle_fourier.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
