"""Publish still-projection docs for the centrality spine model (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.centrality_spine_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.centrality_spine_sim import simulate_centrality_spine

DOC = Path(__file__).resolve().parents[1] / "docs/centrality-spine.md"


def observations():
    return simulate_centrality_spine()


def table_rows(res: dict) -> list[str]:
    return [
        f"| 節点 | {res['nodes']} |",
        f"| 辺 | {res['edges']} |",
        f"| 読む順 | {' '.join(res['spine'])} |",
        f"| 最短経路 | {' '.join(res['path'])} |",
        f"| 経路の歩数 | {res['path_length']} |",
        f"| 経路が辺だけか | {str(res['path_ok']).lower()} |",
        f"| 直線を辺にしたか | {str(res['spine_steps_are_edges']).lower()} |",
        f"| 受け入れ | {str(res['accepted']).lower()} |",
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
    steps = "\n".join(f"- **{{label}}**: ".format(label=label) + " / ".join(body) for label, body in LESSON_STEPS.items())
    frames = numeric_frames(res)
    lesson = lesson_records()
    paired = compare(res)
    rows = "\n".join(table_rows(res))
    return f"""# 中心性の上位と最短経路（静止投影）

模型グラフで、媒介中心性の上位を読む順に並べ、上位のあいだは最短経路で結ぶ。
読む順の直線は辺ではない。中心性の計算は ONTO、図の正本は Aoi
`research/centrality-spine`。ここは経路の各歩が模型の辺であることだけを受け入れる。
模型の順位は現場の重要度ではない。図は再生しない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

## 計算条件

- 節点は `a` から `j` と孤立点 `z`
- 読む順は ONTO の媒介中心性で、同点を残した上位

### 四枚

{{steps}}

静止コマ: {{frames[0]['frames']['title']}}
手送り: {{lesson[0]['frames']['title']}}
対比: {{paired[0]['compare']['title']}}

[計算コード](../fluidlib/centrality_spine_sim.py)

## 再現手順

```sh
python -m scripts.centrality_spine
python -m unittest discover -s tests -p 'test_centrality_spine.py'
```
""".replace("{steps}", steps).replace("{frames[0]['frames']['title']}", frames[0]["frames"]["title"]).replace("{lesson[0]['frames']['title']}", lesson[0]["frames"]["title"]).replace("{paired[0]['compare']['title']}", paired[0]["compare"]["title"])


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
