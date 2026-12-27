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
| 閉形式ピーク質量 | 3 kg |
| 閉形式静止質量 | 1 kg |
| 離散ピーク質量 | 2.9985 kg |
| 離散平均質量 | 1 kg |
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

## 静止投影（アニメーションなし）

五枚は番号付き `card-board` と手送り `guide`、落下鎖の閉形式標本は `spatial`、静止表は `state_frames`、落下と静止は `compare`、同一時刻は `tabs`、動画ラベルは `bento` で残す。波・結晶・裂け目・殻の再生ループは書かない。theme: auto は Pages 側。

### 落下鎖の閉形式標本

```toon
spatial:
  title: 落下鎖の秤読み（閉形式標本）
  x_title: t / s
  y_title: scale mass / M
  anchors:
    "落下中"[2]: 0.45160075575178754,2.9999999999999996
    "静止"[2]: 0.5645009446897344,1
  elements[1]:
    - type: polyline
      name: scale_mass
      points[6]:
        - [2]: 0,0
        - [2]: 0.11290018893794689,0.18749999999999997
        - [2]: 0.22580037787589377,0.7499999999999999
        - [2]: 0.33870056681384064,1.6875
        - [2]: 0.45160075575178754,2.9999999999999996
        - [2]: 0.5645009446897344,1
```

### 五枚のカード

```toon
"card-board":
  title: 五つの実験の静止カード
  numbered: true
  layout: grid
  cards[5]:
    - id: waves
      title: 戻る波
      lines[3]:
        - text: OUTWARD
        - text: VERTICAL JOLT
        - text: REFOCUSING
          tone: tip
      badge: 波
    - id: crystal
      title: 持ち上がる結晶
      lines[3]:
        - text: TIME-LAPSE
        - text: 脚が立方体を持ち上げる
        - text: 速度は印刷なし
          tone: tip
      badge: NaCl
    - id: tear
      title: 波打つ裂け目
      lines[3]:
        - text: 道具は直進
        - text: 裂け目は左右へ
        - text: 波長は印刷なし
          tone: tip
      badge: 裂け
    - id: chain
      title: 落下鎖
      lines[3]:
        - text: F = 3Mg·x/L
        - text: 静止は Mg
        - text: 既存シムを再利用
          tone: tip
      badge: 3Mg
    - id: snap
      title: 遅れて弾ける
      lines[3]:
        - text: RELAXING
        - text: RELEASED
        - text: 遅れは印刷なし
          tone: tip
      badge: 殻
  columns: 3
  caption: Illustrative models · Time scales vary by experiment。測っていない量は置かない。
  footer: "theme: auto は Pages 側。GIF 系列は書かない。"
  tags[3]: 実験,静止投影,落下鎖
  legend[2]{key,label,tone,mark}:
    label,動画ラベル,info,※
    model,模型,success,M
```

### 手送りレッスン

```toon
frames:
  title: 魔法のように見える五つの実験（静止）
  numbered: false
  guide: true
  frames[5]:
    - label: 01 戻る波
      checklist:
        sections[1]:
          - heading: 01 戻る波
            items[2]{label,state}:
              OUTWARD、VERTICAL JOLT、REFOCUSING,info
              縦の衝撃が波の一部を源へ戻す。波速は印刷されていない。,info
    - label: 02 持ち上がる結晶
      checklist:
        sections[1]:
          - heading: 02 持ち上がる結晶
            items[2]{label,state}:
              NaCl · TIME-LAPSE,info
              塩水が蒸発すると小さな結晶が下に育ち立方体を持ち上げる。成長速度は印刷されていない。,info
    - label: 03 波打つ裂け目
      checklist:
        sections[1]:
          - heading: 03 波打つ裂け目
            items[2]{label,state}:
              道具は真っすぐ進む,info
              裂け目は左右に蛇行する。波長は印刷されていない。,info
    - label: 04 落下鎖
      checklist:
        sections[1]:
          - heading: 04 落下鎖
            items[2]{label,state}:
              落下中 F = 3Mg·x/L、静止 F = Mg,info
              既存の falling_chain_sim を再利用する。1.59 Mg と 1.00 Mg は動画ラベル。,info
    - label: 05 遅れて弾ける
      checklist:
        sections[1]:
          - heading: 05 遅れて弾ける
            items[2]{label,state}:
              RELAXING のあと RELEASED,info
              ゴム殻がゆっくり緩み、突然戻る。遅れの数値は印刷されていない。,info
```

### 同一時刻の表

```toon
frames:
  title: 魔法のように見える五つの実験（静止）
  numbered: false
  tabs: true
  frames[5]:
    - label: 01 戻る波
      checklist:
        sections[1]:
          - heading: 01 戻る波
            items[2]{label,state}:
              OUTWARD、VERTICAL JOLT、REFOCUSING,info
              縦の衝撃が波の一部を源へ戻す。波速は印刷されていない。,info
    - label: 02 持ち上がる結晶
      checklist:
        sections[1]:
          - heading: 02 持ち上がる結晶
            items[2]{label,state}:
              NaCl · TIME-LAPSE,info
              塩水が蒸発すると小さな結晶が下に育ち立方体を持ち上げる。成長速度は印刷されていない。,info
    - label: 03 波打つ裂け目
      checklist:
        sections[1]:
          - heading: 03 波打つ裂け目
            items[2]{label,state}:
              道具は真っすぐ進む,info
              裂け目は左右に蛇行する。波長は印刷されていない。,info
    - label: 04 落下鎖
      checklist:
        sections[1]:
          - heading: 04 落下鎖
            items[2]{label,state}:
              落下中 F = 3Mg·x/L、静止 F = Mg,info
              既存の falling_chain_sim を再利用する。1.59 Mg と 1.00 Mg は動画ラベル。,info
    - label: 05 遅れて弾ける
      checklist:
        sections[1]:
          - heading: 05 遅れて弾ける
            items[2]{label,state}:
              RELAXING のあと RELEASED,info
              ゴム殻がゆっくり緩み、突然戻る。遅れの数値は印刷されていない。,info
```

### 静止表

```toon
frames:
  title: 落下鎖の静止表
  numbered: false
  guide: true
  frames[2]:
    - label: 落下中閉形式
      checklist:
        sections[1]:
          - heading: 落下中閉形式
            items[3]{label,state}:
              閉形式質量 / kg  2.9999999999999996,info
              模型質量 / kg  2.9985002499999998,info
              動画ラベル / Mg  1.59,info
    - label: 静止閉形式
      checklist:
        sections[1]:
          - heading: 静止閉形式
            items[3]{label,state}:
              閉形式質量 / kg  1.0,info
              模型質量 / kg  0.9999999999999998,info
              動画ラベル / Mg  1.0,info
```

### 落下と静止

```toon
compare:
  title: 落下中と静止の秤
  sides[2]:
    - label: 動画ラベル 落下中
      body:
        checklist:
          sections[1]:
            - heading: 動画ラベル 落下中
              items[3]{label,state}:
                動画ラベル / Mg  1.59,info
                閉形式ピーク / kg  2.9999999999999996,info
                離散ピーク / kg  2.9985002499999998,info
      tone: warning
      verdict: 1.59 Mg は表示
    - label: 動画ラベル 静止
      body:
        checklist:
          sections[1]:
            - heading: 動画ラベル 静止
              items[3]{label,state}:
                動画ラベル / Mg  1.0,info
                閉形式静止 / kg  1.0,info
                離散平均 / kg  0.9999999999999998,info
      tone: success
      verdict: 1.00 Mg は表示
  caption: 左の 1.59 Mg と右の 1.00 Mg は動画ラベル。離散模型のピークは約 3M、時間平均は約 1M。
```

### 動画ラベル bento

```toon
bento:
  title: 動画ラベルと離散ピーク
  cards[3]:
    - id: fall
      label: 動画 1.59 Mg
      body:
        checklist:
          sections[1]:
            - heading: 動画 1.59 Mg（Mg）
              items[1]{label,state}:
                ラベル  1.59 Mg,info
      tone: accent
    - id: rest
      label: 動画 1.00 Mg
      body:
        checklist:
          sections[1]:
            - heading: 動画 1.00 Mg（Mg）
              items[1]{label,state}:
                ラベル  1.0 Mg,info
    - id: peak
      label: 離散ピーク質量
      body:
        checklist:
          sections[1]:
            - heading: 離散ピーク質量（kg）
              items[1]{label,state}:
                ラベル  2.9985002499999998 kg,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.five_magic_experiments
python -m unittest discover -s tests -p 'test_five_magic_experiments.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
