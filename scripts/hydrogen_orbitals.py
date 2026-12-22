"""Publish still-projection docs for the twenty hydrogen orbitals (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.hydrogen_orbital_guide import LESSON_STEPS, hydrogen_lesson_records, hydrogen_state_frames
from fluidlib.hydrogen_orbital_sim import simulate_hydrogen_orbitals

DOC = Path(__file__).resolve().parents[1] / "docs/hydrogen-orbitals.md"


def observations():
    return simulate_hydrogen_orbitals()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 図の状態数 | {res['figure_state_count']} |",
        f"| 赤道で消える状態 | {res['blank_count']} |",
        f"| 赤道に残る状態 | {res['kept_count']} |",
        f"| 消える側の最大振幅 | {res['equatorial_blank_max']:.12g} |",
        f"| 残る側の最小振幅 | {res['equatorial_kept_min']:.12g} |",
        f"| (4,1,0) の動径節 | {res['radial_nodes_410']} |",
        f"| (4,3,3) の動径節 | {res['radial_nodes_433']} |",
        f"| 赤道で分かれたか | {str(res['equator_separates_states']).lower()} |",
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
    frames = hydrogen_state_frames(res)
    lesson = hydrogen_lesson_records()
    return f"""# 水素軌道（静止投影）

動画 [Hydrogen Wave Functions](https://x.com/mathemetica/status/2135122638431211599)
から、静止で検査できる主張だけを取る。図の 20 状態は `m >= 0` の実軌道。
赤道面では `l - m` が奇数の状態が消える。動径節は `n - l - 1`。
閉形式の正本は SSIS `hydrogen_orbital_reference`。切断平面は動かさない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 図の状態数 | {res['figure_state_count']} |
| 赤道で消える状態 | {res['blank_count']} |
| 赤道に残る状態 | {res['kept_count']} |
| 消える側の最大振幅 | {res['equatorial_blank_max']:.12g} |
| 残る側の最小振幅 | {res['equatorial_kept_min']:.12g} |
| (4,1,0) の動径節 | {res['radial_nodes_410']} |
| (4,3,3) の動径節 | {res['radial_nodes_433']} |
| 赤道で分かれたか | {str(res['equator_separates_states']).lower()} |
| アニメーションしたか | {str(res['animation_played']).lower()} |
<!-- /errors -->

## 計算条件

- 長さの単位は Bohr 半径
- 赤道は theta = pi/2
- 動径節は半径 0.01 刻みの符号変化

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}

[計算コード](../fluidlib/hydrogen_orbital_sim.py)

## 再現手順

```sh
python -m scripts.hydrogen_orbitals
python -m unittest discover -s tests -p 'test_hydrogen_orbitals.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
