"""Publish still-projection docs for the radiation-shield figure (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.radiation_shield_guide import LESSON_STEPS, radiation_lesson_records, radiation_state_frames
from fluidlib.radiation_shield_sim import simulate_radiation_shield

DOC = Path(__file__).resolve().parents[1] / "docs/radiation-shield.md"


def observations():
    return simulate_radiation_shield()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 鉛 5 cm の透過 | {res['five_layer_transmission']:.12g} |",
        f"| 図の鉛の表示 | {res['printed_lead_transmission']:.12g} |",
        f"| 表示と閉形式を同一視したか | {str(res['printed_label_is_exact_fraction']).lower()} |",
        f"| 水素散乱で毎回半分になったか | {str(res['hydrogen_halves_each_hit']).lower()} |",
        f"| アルファ崩壊の娘核質量数 | {res['alpha_daughter_mass']} |",
        f"| アルファ崩壊の娘核原子番号 | {res['alpha_daughter_charge']} |",
        f"| 原子炉の模型か | {str(res['reactor_model']).lower()} |",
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
    frames = radiation_state_frames(res)
    lesson = radiation_lesson_records()
    rows = "\n".join(table_rows(res))
    return f"""# 放射線の遮蔽（静止投影）

動画 [Types of Radiation](https://x.com/cosmosarcive/status/2135006612729557295)
から、静止で検査できる主張だけを取る。ガンマ線は `I = I0 exp(-mu x)`。
鉛の半価層 1 cm を 5 枚通すと閉形式では 3.125% が残る。図の 3.3% は表示ラベル。
水素との散乱では平均エネルギーが半分になる。原子炉の模型は置かない。
閉形式の正本は SSIS `radiation_shield_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

## 計算条件

- 鉛の半価層は 1 cm
- 中性子の初期平均エネルギーは 8
- 水素散乱を 4 回

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}

[計算コード](../fluidlib/radiation_shield_sim.py)

## 再現手順

```sh
python -m scripts.radiation_shield
python -m unittest discover -s tests -p 'test_radiation_shield.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
