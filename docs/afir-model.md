# AFIR 模型の離散降下（静止投影）

短い動画 [人工の力で反応を探す](https://x.com/gijutsu_himitsu/status/2134487437699396013)
から、**静止で検査できる主張だけ**を取る。DFT は走らせない。SSIS
`afir_linear_bias_reference` の二重井戸に線形バイアスを足し、離散の勾配降下で傾いた障壁を下る。
力を外したあとの模型障壁も静止で残す。動画ラベル 0/96、67/96、2.1 eV、1.2 eV は
このシミュレーションの出力ではない。

## 数値受け入れ

臨界バイアスを超えると反応物 x=+1 から降下して x<0 へ進む。弱いバイアスでは反応物側に戻る。
バイアスを外すと模型障壁は B のまま。動画の eV とは別量である。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 臨界バイアス α | 1.53960071784 |
| 強い力で越えたか | true |
| 弱い力で戻ったか | true |
| 模型障壁 B | 1 |
| 走査上の無バイアス障壁 | 1 |
| 動画ラベル 0/96 | 0/96 |
| 動画ラベル 67/96 | 67/96 |
| 動画ラベル 2.1 eV | 2.1 |
| 動画ラベル 1.2 eV | 1.2 |
| DFT を走らせたか | false |
| 模型が動画 DFT を再現するか | false |
<!-- /errors -->

差は離散降下の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- 模型: E(x)=B(x²−1)²、B=1、F(x)=E(x)+αx
- 強いバイアス: α_crit + 0.1
- 弱いバイアス: 0.2
- 降下: η=0.05、80 歩
- 観測は既存格子点のみ

### 四枚

- **01 模型**: SSIS の二重井戸 E(x)=B(x²−1)² に線形バイアス αx を足す / DFT は走らせない。動画の eV は表示ラベル。
- **02 傾ける**: 人工の力は地形を傾けるのと同じ / α が臨界を超えると反応物側から下りられる。
- **03 降下**: 離散の勾配降下で傾いた障壁を下る / 弱いバイアスでは反応物側に戻る。
- **04 力を外す**: バイアスを外すと模型の峠 B が戻る / 2.1 eV と 1.2 eV は動画ラベルであり模型障壁ではない。

[計算コード](../fluidlib/afir_model_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、傾けた障壁と外した障壁は `spatial`、静止表は `state_frames`、二つの障壁は `compare`、同一時刻は `tabs`、動画ラベルは `bento` で残す。分子の再生や GIF 系列は書かない。theme: auto は Pages 側。

### 傾けた障壁

```toon
spatial:
  title: 傾けた模型障壁
  x_title: x
  y_title: F(x)=E(x)+αx
  anchors:
    "反応物"[2]: 1,1.6396007178390022
    "生成物"[2]: -1,-1.6396007178390022
  elements[1]:
    - type: polyline
      name: tilted
      points[9]:
        - [2]: 1,1.6396007178390022
        - [2]: 0.75,1.4211067883792516
        - [2]: 0.5,1.382300358919501
        - [2]: 0.25,1.2888064294597505
        - [2]: 0,1
        - [2]: -0.25,0.46900607054024945
        - [2]: -0.5,-0.2573003589195011
        - [2]: -0.75,-1.0382942883792516
        - [2]: -1,-1.6396007178390022
```

### 外した障壁

```toon
spatial:
  title: 力を外した模型障壁
  x_title: x
  y_title: E(x)=B(x²−1)²
  anchors:
    "反応物"[2]: 1,0
    "峠"[2]: 0,1
  elements[1]:
    - type: polyline
      name: unbiased
      points[9]:
        - [2]: 1,0
        - [2]: 0.75,0.19140625
        - [2]: 0.5,0.5625
        - [2]: 0.25,0.87890625
        - [2]: 0,1
        - [2]: -0.25,0.87890625
        - [2]: -0.5,0.5625
        - [2]: -0.75,0.19140625
        - [2]: -1,0
```

### 四枚のカード

```toon
"card-board":
  title: AFIR 模型の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: model
      title: 模型
      lines[3]:
        - text: 二重井戸
        - text: SSIS 閉形式
        - text: DFT なし
          tone: tip
      badge: E(x)
    - id: tilt
      title: 傾ける
      lines[3]:
        - text: 人工の力
        - text: 下り坂
        - text: 模型
          tone: tip
      badge: αx
    - id: descent
      title: 降下
      lines[3]:
        - text: 離散ステップ
        - text: 臨界超えで越える
        - text: 静止
          tone: tip
      badge: ∇
    - id: unbias
      title: 力を外す
      lines[3]:
        - text: 峠が戻る
        - text: 動画 eV はラベル
        - text: 合わせ込みなし
          tone: tip
      badge: B
  columns: 2
  caption: "四枚を静止カードに並べた。分子の再生も DFT も書かない。theme: auto は Pages 側。"
  tags[3]: AFIR,模型,静止投影
  legend[2]{key,label,tone,mark}:
    model,模型,info,∩
    video,動画,success,※
```

### 手送りレッスン

```toon
frames:
  title: AFIR 模型の離散降下（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 模型
      checklist:
        sections[1]:
          - heading: 01 模型
            items[2]{label,state}:
              SSIS の二重井戸 E(x)=B(x²−1)² に線形バイアス αx を足す,info
              DFT は走らせない。動画の eV は表示ラベル。,info
    - label: 02 傾ける
      checklist:
        sections[1]:
          - heading: 02 傾ける
            items[2]{label,state}:
              人工の力は地形を傾けるのと同じ,info
              α が臨界を超えると反応物側から下りられる。,info
    - label: 03 降下
      checklist:
        sections[1]:
          - heading: 03 降下
            items[2]{label,state}:
              離散の勾配降下で傾いた障壁を下る,info
              弱いバイアスでは反応物側に戻る。,info
    - label: 04 力を外す
      checklist:
        sections[1]:
          - heading: 04 力を外す
            items[2]{label,state}:
              バイアスを外すと模型の峠 B が戻る,info
              2.1 eV と 1.2 eV は動画ラベルであり模型障壁ではない。,info
```

### 同一時刻の表

```toon
frames:
  title: AFIR 模型の離散降下（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 模型
      checklist:
        sections[1]:
          - heading: 01 模型
            items[2]{label,state}:
              SSIS の二重井戸 E(x)=B(x²−1)² に線形バイアス αx を足す,info
              DFT は走らせない。動画の eV は表示ラベル。,info
    - label: 02 傾ける
      checklist:
        sections[1]:
          - heading: 02 傾ける
            items[2]{label,state}:
              人工の力は地形を傾けるのと同じ,info
              α が臨界を超えると反応物側から下りられる。,info
    - label: 03 降下
      checklist:
        sections[1]:
          - heading: 03 降下
            items[2]{label,state}:
              離散の勾配降下で傾いた障壁を下る,info
              弱いバイアスでは反応物側に戻る。,info
    - label: 04 力を外す
      checklist:
        sections[1]:
          - heading: 04 力を外す
            items[2]{label,state}:
              バイアスを外すと模型の峠 B が戻る,info
              2.1 eV と 1.2 eV は動画ラベルであり模型障壁ではない。,info
```

### 静止表

```toon
frames:
  title: AFIR 模型の静止表
  numbered: false
  guide: true
  frames[3]:
    - label: 傾ける
      checklist:
        sections[1]:
          - heading: 傾ける
            items[3]{label,state}:
              終点 x  -1.162707497060934,info
              模型障壁  1.0,info
              動画 eV  2.1,info
    - label: 弱い力
      checklist:
        sections[1]:
          - heading: 弱い力
            items[3]{label,state}:
              終点 x  0.973994353231338,info
              模型障壁  1.0,info
              動画 eV  2.1,info
    - label: 力を外す
      checklist:
        sections[1]:
          - heading: 力を外す
            items[3]{label,state}:
              終点 x  -1.162707497060934,info
              模型障壁  1.0,info
              動画 eV  1.2,info
```

### 傾けと外し

```toon
compare:
  title: 傾けた障壁と外した障壁
  sides[2]:
    - label: 傾けた障壁
      body:
        checklist:
          sections[1]:
            - heading: 傾けた障壁
              items[2]{label,state}:
                α  1.6396007178390022,info
                終点 x  -1.162707497060934,info
      tone: info
      verdict: 降下で越える
    - label: 外した障壁
      body:
        checklist:
          sections[1]:
            - heading: 外した障壁
              items[2]{label,state}:
                B  1.0,info
                動画 2.1 eV  2.1,info
      tone: success
      verdict: 模型の峠
  caption: 同じ模型座標。左は線形バイアスあり、右はバイアスなし。動画の eV ではない。
```

### 動画ラベル bento

```toon
bento:
  title: 模型障壁と動画ラベル
  cards[3]:
    - id: barrier
      label: 模型障壁 B
      body:
        checklist:
          sections[1]:
            - heading: 模型障壁 B
              items[1]{label,state}:
                受入  1.0,info
      tone: accent
    - id: hi
      label: 動画 2.1 eV
      body:
        checklist:
          sections[1]:
            - heading: 動画 2.1 eV（eV）
              items[1]{label,state}:
                受入  2.1 eV,info
    - id: lo
      label: 動画 1.2 eV
      body:
        checklist:
          sections[1]:
            - heading: 動画 1.2 eV（eV）
              items[1]{label,state}:
                受入  1.2 eV,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.afir_model
python -m unittest discover -s tests -p 'test_afir_model.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
