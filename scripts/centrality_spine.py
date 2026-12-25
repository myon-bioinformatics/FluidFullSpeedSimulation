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
        f"| グラフ | {res['graphs']} |",
        f"| 経路が辺だけか | {str(res['path_ok']).lower()} |",
        f"| 受け入れ | {str(res['accepted']).lower()} |",
        f"| アニメーションしたか | {str(res['animation_played']).lower()} |",
        *[
            f"| {row['name']} の経路 | {' '.join(row['path']) or 'なし'} |"
            for row in res["cases"]
        ],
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

既存の回路と橋の模型で、媒介中心性の上位を読む順に並べ、届く上位のあいだは最短経路で結ぶ。
読む順の直線は辺ではない。中心性の計算は ONTO、図の正本は Aoi
`research/centrality-spine`。ここは経路の各歩が回路の辺であることだけを受け入れる。
模型の順位は現場の重要度ではない。図は再生しない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

## 計算条件

- 橋の模型、お金、金、レアメタル、血液循環、蒸留、火力、金属、蒸気、冷媒、部屋、ヒートポンプ、脳脊髄液、出口
- MONIAC、樽、初留、本留、ししおどし、杯、U 字管、びん、臓器、そうめん、竹、垂らし
- LNG の水の輪、水時計、雨の流出、吸収の止まった脳脊髄液、木が吸う樽、開いた経路と止まった経路の対
- ダム決壊、RNA、流体継手、ダニエル電池、原子の殻、SIR、二段 RC、待ち行列、決済
- 作動流体の速さ、傾いた樋、じょうごつきの樋、三つの水時計、ベルヌーイの物体、ベルヌーイのつかみ
- Willans の火力、捕食、競争、相互抑制、薬物動態、崩壊、反応、熱、遺伝子、ネフロン、ケモスタット、振動子、膜、免疫、橋回路
- 水槽の積分と排水、オリフィス、輸送遅れ、堰、浮き弁、連結の環、水撃、燃料と血流の行き先
- 熱拡散、音響管、浅水、ポアズイユの殻、弦、リンク鎖、コッククロフト・ウォルトン、鉛の層、中性子、歩行
- 調速機、ラック、踏み板、天秤、五節、二重振り子、導体レール、酵素、電離、電池、サイトカイン、尿素、吸着、収穫
- 相互誘導、連成、二体ばね、RLC、RL、ローレンツ、フィッツヒュー・南雲、ヘモグロビン、ラビ、真空、発熱、放射、惑星、熱暴走、滴定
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
