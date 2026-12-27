# 黄金螺旋（静止投影）

r(θ) = a exp(k θ)、k = 2 ln(φ)/π。四分の一回転で半径が φ 倍になることを
離散標本で受け入れる。これは幾何であり、エネルギー保存ではない。黄金螺旋は
回転抵抗の減衰を止めない。閉形式の正本は SSIS `golden_spiral_geometry_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた a | 1 |
| φ | 1.61803398875 |
| k | 0.30634896253 |
| 四分の一回転比の最大誤差 | `< 1e-12` |
| 四分の一回転を受け入れ | true |
| 幾何か | true |
| 減衰則か | false |
| 黄金回転がエネルギーを保存するか | false |
| 回転抵抗の減衰を止めるか | false |
| アニメーションしたか | false |
<!-- /errors -->

差は閉形式標本の丸めであり、減衰の模型ではない。

## 計算条件

- a = 1
- θ ∈ [0, 2π] rad、17 点
- 観測は既存格子点と四分の一回転の対のみ

### 四枚

- **01 閉形式**: r(θ) = a exp(k θ)、k = 2 ln(φ)/π / φ = (1+√5)/2。これは幾何であり減衰則ではない。
- **02 四分の一回転**: Δθ = π/2 で半径は φ 倍 / 離散標本でその比を受け入れる。
- **03 標本**: 述べた a と θ 格子で SSIS 閉形式を標本する / 螺旋は動かさない。
- **04 減衰ではない**: 黄金比の自己相似性はエネルギー保存ではない / 回転抵抗の減衰を止める、とは言わない。

[計算コード](../fluidlib/golden_spiral_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、螺旋と半径は `spatial`、静止表は `state_frames`、四分の一回転は `compare`、同一時刻は `tabs`、受入は `bento` で残す。螺旋は動かさない。theme: auto は Pages 側。

### 螺旋の平面標本

```toon
spatial:
  title: 黄金螺旋の離散標本
  x_title: x
  y_title: y
  anchors:
    "始点"[2]: 1,0
    "四分の一回転"[2]: 9.907600726170916e-17,1.618033988749895
  elements[1]:
    - type: polyline
      name: golden_spiral
      points[17]:
        - [2]: 1,0
        - [2]: 1.0419868927889646,0.43160510280818937
        - [2]: 0.8994537199739338,0.8994537199739335
        - [2]: 0.5490101716025568,1.3254278021636725
        - [2]: 9.907600726170916e-17,1.618033988749895
        - [2]: -0.6983517260615429,1.6859702083644375
        - [2]: -1.4553466902253547,1.455346690225355
        - [2]: -2.1445872335348937,0.8883171178223493
        - [2]: -2.6180339887498945,3.206166944381536e-16
        - [2]: -2.7279571011534025,-1.129956828869732
        - [2]: -2.354800410199289,-2.3548004101992883
        - [2]: -1.4373272894249076,-3.4700150356985646
        - [2]: -7.781530634423579e-16,-4.23606797749979
        - [2]: 1.8283085549312763,-4.413927309517839
        - [2]: 3.810147100424642,-3.810147100424644
        - [2]: 5.614602269233457,-2.3256444072472577
        - [2]: 6.854101966249684,-1.678770806799451e-15
```

### 半径 r(θ)

```toon
spatial:
  title: 黄金螺旋の半径 r(θ)
  x_title: θ / rad
  y_title: r(θ)
  anchors:
    "θ=0"[2]: 0,1
    "四分の一回転"[2]: 1.5707963267948966,1.618033988749895
  elements[1]:
    - type: polyline
      name: radius
      points[17]:
        - [2]: 0,1
        - [2]: 0.39269908169872414,1.1278384855616823
        - [2]: 0.7853981633974483,1.272019649514069
        - [2]: 1.1780972450961724,1.4346327151126494
        - [2]: 1.5707963267948966,1.618033988749895
        - [2]: 1.9634954084936207,1.8248810034590095
        - [2]: 2.356194490192345,2.0581710272714924
        - [2]: 2.748893571891069,2.3212844944248117
        - [2]: 3.141592653589793,2.6180339887498945
        - [2]: 3.5342917352885173,2.9527194890206916
        - [2]: 3.9269908169872414,3.3301906767855614
        - [2]: 4.319689898685965,3.7559172095374604
        - [2]: 4.71238898038469,4.23606797749979
        - [2]: 5.105088062083414,4.777600492479701
        - [2]: 5.497787143782138,5.388361704057053
        - [2]: 5.890486225480862,6.077201703962271
        - [2]: 6.283185307179586,6.854101966249684
```

### 四枚のカード

```toon
"card-board":
  title: 黄金螺旋の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: form
      title: 閉形式
      lines[3]:
        - text: a exp(k θ)
        - text: k = 2 ln(φ)/π
        - text: 幾何
          tone: tip
      badge: r
    - id: quarter
      title: 四分の一回転
      lines[3]:
        - text: 半径は φ 倍
        - text: 離散比
        - text: 受入
          tone: tip
      badge: φ
    - id: samples
      title: 標本
      lines[3]:
        - text: 述べた格子
        - text: SSIS 閉形式
        - text: 静止
          tone: tip
      badge: θ
    - id: not-damp
      title: 減衰ではない
      lines[3]:
        - text: エネルギー保存ではない
        - text: 減衰を止めない
        - text: 幾何のみ
          tone: tip
      badge: ≠
  columns: 2
  caption: "離散標本を静止で残す。螺旋の再生は書かない。theme: auto は Pages 側。"
  tags[3]: 黄金螺旋,幾何,静止投影
```

### 手送りレッスン

```toon
frames:
  title: 黄金螺旋（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 閉形式
      checklist:
        sections[1]:
          - heading: 01 閉形式
            items[2]{label,state}:
              r(θ) = a exp(k θ)、k = 2 ln(φ)/π,info
              φ = (1+√5)/2。これは幾何であり減衰則ではない。,info
    - label: 02 四分の一回転
      checklist:
        sections[1]:
          - heading: 02 四分の一回転
            items[2]{label,state}:
              Δθ = π/2 で半径は φ 倍,info
              離散標本でその比を受け入れる。,info
    - label: 03 標本
      checklist:
        sections[1]:
          - heading: 03 標本
            items[2]{label,state}:
              述べた a と θ 格子で SSIS 閉形式を標本する,info
              螺旋は動かさない。,info
    - label: 04 減衰ではない
      checklist:
        sections[1]:
          - heading: 04 減衰ではない
            items[2]{label,state}:
              黄金比の自己相似性はエネルギー保存ではない,info
              回転抵抗の減衰を止める、とは言わない。,info
```

### 同一時刻の表

```toon
frames:
  title: 黄金螺旋（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 閉形式
      checklist:
        sections[1]:
          - heading: 01 閉形式
            items[2]{label,state}:
              r(θ) = a exp(k θ)、k = 2 ln(φ)/π,info
              φ = (1+√5)/2。これは幾何であり減衰則ではない。,info
    - label: 02 四分の一回転
      checklist:
        sections[1]:
          - heading: 02 四分の一回転
            items[2]{label,state}:
              Δθ = π/2 で半径は φ 倍,info
              離散標本でその比を受け入れる。,info
    - label: 03 標本
      checklist:
        sections[1]:
          - heading: 03 標本
            items[2]{label,state}:
              述べた a と θ 格子で SSIS 閉形式を標本する,info
              螺旋は動かさない。,info
    - label: 04 減衰ではない
      checklist:
        sections[1]:
          - heading: 04 減衰ではない
            items[2]{label,state}:
              黄金比の自己相似性はエネルギー保存ではない,info
              回転抵抗の減衰を止める、とは言わない。,info
```

### 静止表

```toon
frames:
  title: 黄金螺旋の静止表
  numbered: false
  guide: true
  frames[2]:
    - label: 始め
      checklist:
        sections[1]:
          - heading: 始め
            items[3]{label,state}:
              θ / rad  0.0,info
              半径  1.0,info
              x  1.0,info
    - label: 四分の一回転
      checklist:
        sections[1]:
          - heading: 四分の一回転
            items[3]{label,state}:
              θ / rad  1.5707963267948966,info
              半径  1.618033988749895,info
              x  9.907600726170916e-17,info
```

### 四分の一回転

```toon
compare:
  title: 四分の一回転の半径比
  sides[2]:
    - label: θ
      body:
        checklist:
          sections[1]:
            - heading: θ
              items[2]{label,state}:
                θ / rad  0.0,info
                半径  1.0,info
      tone: info
      verdict: r(θ)
    - label: θ+π/2
      body:
        checklist:
          sections[1]:
            - heading: θ+π/2
              items[3]{label,state}:
                θ / rad  1.5707963267948966,info
                半径  1.618033988749895,info
                比  1.618033988749895,info
      tone: success
      verdict: φ 倍
  caption: 左は始めの半径、右は π/2 後。比は φ。エネルギー保存ではない。
```

### 受入 bento

```toon
bento:
  title: 黄金螺旋の離散受入
  cards[3]:
    - id: phi
      label: φ
      body:
        checklist:
          sections[1]:
            - heading: φ
              items[1]{label,state}:
                受入  1.618033988749895,info
      tone: accent
    - id: k
      label: 成長率 k
      body:
        checklist:
          sections[1]:
            - heading: 成長率 k
              items[1]{label,state}:
                受入  0.30634896253003313,info
    - id: err
      label: 四分の一回転比の誤差
      body:
        checklist:
          sections[1]:
            - heading: 四分の一回転比の誤差
              items[1]{label,state}:
                受入  4.440892098500626e-16,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.golden_spiral
python -m unittest discover -s tests -p 'test_golden_spiral.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
