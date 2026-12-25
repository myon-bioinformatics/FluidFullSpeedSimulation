# 中心性の上位と最短経路（静止投影）

既存の回路と橋の模型で、媒介中心性の上位を読む順に並べ、届く上位のあいだは最短経路で結ぶ。
読む順の直線は辺ではない。中心性の計算は ONTO、図の正本は Aoi
`research/centrality-spine`。ここは経路の各歩が回路の辺であることだけを受け入れる。
模型の順位は現場の重要度ではない。図は再生しない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| グラフ | 15 |
| 経路が辺だけか | true |
| 受け入れ | true |
| アニメーションしたか | false |
| bridge の経路 | a c d |
| ffss-money の経路 | bank-a central-bank bank-b |
| ffss-gold の経路 | bank-a vault bank-b |
| ffss-rare-metal の経路 | market maker-a refiner-a mine |
| ffss-circulation の経路 | artery brain vein |
| ffss-still の経路 | pot receiver |
| ffss-thermal-coal の経路 | aux steam boiler fuel |
| ffss-thermal-lng の経路 | steam hrsg gt |
| ffss-metal の経路 | air off-8h burner |
| ffss-steam の経路 | feed boiler furnace |
| ffss-r32 の経路 | compressor condenser |
| ffss-house の経路 | heat room+2 outdoor |
| ffss-heat-pump の経路 | condenser compressor evaporator |
| ffss-csf の経路 | blood subarachnoid-1 |
| ffss-outlets の経路 | なし |
<!-- /errors -->

## 計算条件

- 橋の模型、お金、金、レアメタル、血液循環、蒸留、火力、金属、蒸気、冷媒、部屋、ヒートポンプ、脳脊髄液、出口
- 読む順は ONTO の媒介中心性で、同点を残した上位

### 四枚

- **01 模型**: 二つの三角を橋でつなぐ / ハブと孤立点も置く
- **02 評価**: 媒介中心性は ONTO が計算する / 次数の上位とは一致しない
- **03 読む順**: 上位を同点ごと直線に並べる / その直線は辺ではない
- **04 経路**: 上位のあいだは模型の最短経路 / 図は再生しない

静止コマ: 上位の読む順と経路
手送り: 中心性の上位と最短経路
対比: 直線と経路

[計算コード](../fluidlib/centrality_spine_sim.py)

## 再現手順

```sh
python -m scripts.centrality_spine
python -m unittest discover -s tests -p 'test_centrality_spine.py'
```
