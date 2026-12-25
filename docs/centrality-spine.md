# 中心性の上位と最短経路（静止投影）

既存の回路と橋の模型で、媒介中心性の上位を読む順に並べ、届く上位のあいだは最短経路で結ぶ。
読む順の直線は辺ではない。中心性の計算は ONTO、図の正本は Aoi
`research/centrality-spine`。ここは経路の各歩が回路の辺であることだけを受け入れる。
模型の順位は現場の重要度ではない。図は再生しない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| グラフ | 74 |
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
| ffss-moniac の経路 | side header store |
| ffss-cask の経路 | kentucky-ground air kentucky-top |
| ffss-still-cuts の経路 | brouillis pot tails1 |
| ffss-still-bonne の経路 | heads pot heart |
| ffss-shishi の経路 | basin tube bucket |
| ffss-cup の経路 | bowl cup bucket |
| ffss-utube の経路 | left right |
| ffss-bottle の経路 | basin bottle |
| ffss-organ の経路 | cleared kidney plasma |
| ffss-somen の経路 | take/1:0 floor take/1:9 |
| ffss-bamboo の経路 | take/0:9 take/0:8 take/0:7 |
| ffss-drape の経路 | basin take/1:19 take/1:18 take/1:17 take/1:16 take/1:15 take/1:14 take/1:13 take/1:12 take/1:11 take/1:10 take/1:9 take/1:8 take/1:7 take/1:6 take/1:5 take/1:4 take/1:3 take/1:2 take/1:1 take/1:0 take/0:39 take/0:38 take/0:37 take/0:36 take/0:35 take/0:34 take/0:33 take/0:32 take/0:31 take/0:30 take/0:29 |
| ffss-steam-lng の経路 | exhaust gt grid |
| ffss-clock の経路 | clock sea |
| ffss-rain の経路 | sky plane:19 |
| ffss-csf-blocked の経路 | blood ventricles-1 subarachnoid-1 |
| ffss-cask-soak の経路 | air scotland scotland:wood |
| ffss-csf-paired の経路 | subarachnoid-1 blood ventricles-2 subarachnoid-2 |
| ffss-dam の経路 | bed:14 bed:15 bed:16 |
| ffss-rna-turnover の経路 | degraded baseline supply |
| ffss-rna-competition の経路 | なし |
| ffss-coupling-filled の経路 | drive chamber turbine load |
| ffss-coupling-locked の経路 | drive load |
| ffss-coupling-empty の経路 | なし |
| ffss-daniell-none の経路 | cu2_anode cu2_cathode |
| ffss-daniell-porous の経路 | so4_anode so4_cathode |
| ffss-daniell-wall の経路 | なし |
| ffss-atom の経路 | K L M |
| ffss-sir の経路 | R I S |
| ffss-rc2 の経路 | gnd v1 vin |
| ffss-traffic の経路 | in queue out |
| ffss-packet の経路 | drop buffer in |
| ffss-supply の経路 | factory store |
| ffss-settlement の経路 | bank-a bank-b |
| ffss-speed の経路 | sea t1 |
| ffss-flume の経路 | flume:0 flume:1 flume:2 flume:3 flume:4 flume:5 flume:6 flume:7 flume:8 flume:9 flume:10 |
| ffss-flume-hopper の経路 | flume:0 flume:1 flume:2 flume:3 flume:4 flume:5 flume:6 flume:7 flume:8 flume:9 flume:10 flume:11 |
| ffss-clock-shapes の経路 | clepsydra sea cone |
| ffss-bernoulli の経路 | downstream upper upstream |
| ffss-gripper の経路 | ambient gap supply |
| ffss-willans-coal の経路 | steam boiler fuel |
| ffss-willans-lng の経路 | gt grid steam |
| ffss-predator の経路 | predator prey |
| ffss-compete の経路 | n1 n2 |
| ffss-toggle の経路 | u v |
| ffss-pk の経路 | eliminated central peripheral |
| ffss-bateman の経路 | A B C |
| ffss-consecutive の経路 | A B C |
| ffss-reversible の経路 | A B |
| ffss-thermal2 の経路 | body1 body2 |
| ffss-gene の経路 | mrna protein |
| ffss-nephron の経路 | medulla plasma urine |
| ffss-chemostat の経路 | biomass substrate feed |
| ffss-brusselator の経路 | A X Y B |
| ffss-facilitated の経路 | inside outside |
| ffss-henry の経路 | gas liquid |
| ffss-donnan の経路 | inside outside |
| ffss-immune の経路 | cytokine effector |
| ffss-wheatstone-bridge の経路 | gnd va vs |
<!-- /errors -->

## 計算条件

- 橋の模型、お金、金、レアメタル、血液循環、蒸留、火力、金属、蒸気、冷媒、部屋、ヒートポンプ、脳脊髄液、出口
- MONIAC、樽、初留、本留、ししおどし、杯、U 字管、びん、臓器、そうめん、竹、垂らし
- LNG の水の輪、水時計、雨の流出、吸収の止まった脳脊髄液、木が吸う樽、開いた経路と止まった経路の対
- ダム決壊、RNA、流体継手、ダニエル電池、原子の殻、SIR、二段 RC、待ち行列、決済
- 作動流体の速さ、傾いた樋、じょうごつきの樋、三つの水時計、ベルヌーイの物体、ベルヌーイのつかみ
- Willans の火力、捕食、競争、相互抑制、薬物動態、崩壊、反応、熱、遺伝子、ネフロン、ケモスタット、振動子、膜、免疫、橋回路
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
