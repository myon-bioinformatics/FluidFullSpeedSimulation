# 魔法のように見える五つの実験（静止投影）

短い動画 [Five Physics Experiments That Look Like Magic](https://x.com/rwphysics/status/2134352289829937424)
から、**静止で検査できる主張だけ**を取る。フッタは Illustrative models · Time scales vary by experiment。
波速・結晶の成長速度・裂け目の波長・スナップの遅れは印刷されていないので、模型も測ったふりをしない。
落下鎖は既存の `fluidlib.falling_chain_sim` と SSIS `falling_chain_reference` を再利用する。
動画の 1.59 Mg と 1.00 Mg はこのシミュレーションの出力ではない。

## 数値受け入れ

落下鎖の離散ピークは約 3M、時間平均は約 1M。閉形式は落下中 3M·(x/L)、静止 M。
動画ラベル 1.59 Mg は模型をその桁に合わせていない。印刷の無い量は false のまま残す。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 波速を印刷したか | false |
| 結晶成長速度を印刷したか | false |
| 波長を印刷したか | false |
| スナップ遅れを印刷したか | false |
| 波速を捏造したか | false |
| 結晶成長を捏造したか | false |
| 波長を捏造したか | false |
| スナップ遅れを捏造したか | false |
| 閉形式ピーク質量 | 3 |
| 閉形式静止質量 | 1 |
| 離散ピーク質量 | 2.9985 |
| 離散平均質量 | 1 |
| 動画ラベル 1.59 Mg | 1.59 |
| 動画ラベル 1.00 Mg | 1.00 |
| 模型が 1.59 を再現するか | false |
| 既存落下鎖シムを再利用したか | true |
<!-- /errors -->

差は離散積分の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- 鎖: M = 1 kg、L = 1 m、既存 `simulate_falling_chain`
- 閉形式標本: 落下区間の既存分点と、落下後 1.25 T
- 波・結晶・裂け目・殻: 印刷ラベルのみ
- 観測は既存格子点のみ

### 五枚

- **01 戻る波**: OUTWARD、VERTICAL JOLT、REFOCUSING / 縦の衝撃が波の一部を源へ戻す。波速は印刷されていない。
- **02 持ち上がる結晶**: NaCl · TIME-LAPSE / 塩水が蒸発すると小さな結晶が下に育ち立方体を持ち上げる。成長速度は印刷されていない。
- **03 波打つ裂け目**: 道具は真っすぐ進む / 裂け目は左右に蛇行する。波長は印刷されていない。
- **04 落下鎖**: 落下中 F = 3Mg·x/L、静止 F = Mg / 既存の falling_chain_sim を再利用する。1.59 Mg と 1.00 Mg は動画ラベル。
- **05 遅れて弾ける**: RELAXING のあと RELEASED / ゴム殻がゆっくり緩み、突然戻る。遅れの数値は印刷されていない。

[計算コード](../fluidlib/five_magic_experiments_sim.py)

## 再現手順

[GIF不要の原稿](five-magic-experiments-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.five_magic_experiments --rich-markdown > docs/five-magic-experiments-rich.md
python -m scripts.five_magic_experiments
python -m unittest discover -s tests -p 'test_five_magic_experiments.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
