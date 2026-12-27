# 回転抵抗（静止投影）

I dω/dt = -b ω を離散積分する。b = 0 では ω とエネルギーが述べた許容内で一定、
b > 0 ではエネルギーが減り、離散エネルギーは E0 exp(-2 (b/I) t) に近い。
強い風をゼロ抵抗とはしない。黄金螺旋が減衰を止めるとは言わない。
閉形式の正本は SSIS `rigid_rotor_linear_drag_reference`。
駆動減衰振動子・スピン歳差・回転直線機構は別模型。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 真空の b | 0 N·m·s |
| 真空の終わりの ω | 10 rad/s |
| 真空の終わりの E | 50 J |
| 真空で ω と E が一定か | true |
| 正の抵抗の b | 0.2 N·m·s |
| 正の抵抗の終わりの E | 10.0948258997 J |
| 正の抵抗で E が減ったか | true |
| 正の抵抗の E 相対誤差 | 4.553e-15 |
| 閉形式に近いか | true |
| 強い風を真空としたか | false |
| 黄金螺旋が減衰を止めるか | false |
| アニメーションしたか | false |
<!-- /errors -->

差は RK4 の丸めであり、連続極限の証明ではない。

## 計算条件

- I = 1 kg·m²、ω0 = 10 rad/s、t ∈ [0, 4] s
- 真空は b = 0 N·m·s、正の抵抗は b = 0.2 N·m·s
- 強い風の対照は b = 1 N·m·s（真空ではない）
- 観測は既存格子点のみ

### 四枚

- **01 方程式**: I dω/dt = -b ω / 線形の回転抵抗。駆動振動子・スピン歳差・回転直線機構とは別。
- **02 真空**: b = 0 なら ω とエネルギーは一定 / 述べた許容内で受け入れる。
- **03 正の抵抗**: b > 0 ならエネルギーは減る / 離散エネルギーは E0 exp(-2 (b/I) t) に近い。
- **04 非主張**: 強い風は真空極限ではない / 黄金螺旋は減衰を止めない。

[計算コード](../fluidlib/rotational_drag_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、真空と正の抵抗のエネルギーは `spatial`、静止表は `state_frames`、二条件は `compare`、同一時刻は `tabs`、受入は `bento` で残す。回転の再生は書かない。theme: auto は Pages 側。

### 真空のエネルギー

```toon
spatial:
  title: 真空のエネルギー
  x_title: t / s
  y_title: E(t) / J
  anchors:
    "始め"[2]: 0,50
    "終わり"[2]: 4,50
  elements[1]:
    - type: polyline
      name: energy
      points[41]:
        - [2]: 0,50
        - [2]: 0.1,50
        - [2]: 0.2,50
        - [2]: 0.3,50
        - [2]: 0.4,50
        - [2]: 0.5,50
        - [2]: 0.6,50
        - [2]: 0.7000000000000001,50
        - [2]: 0.8,50
        - [2]: 0.9,50
        - [2]: 1,50
        - [2]: 1.1,50
        - [2]: 1.2,50
        - [2]: 1.3,50
        - [2]: 1.4000000000000001,50
        - [2]: 1.5,50
        - [2]: 1.6,50
        - [2]: 1.7,50
        - [2]: 1.8,50
        - [2]: 1.9000000000000001,50
        - [2]: 2,50
        - [2]: 2.1,50
        - [2]: 2.2,50
        - [2]: 2.3000000000000003,50
        - [2]: 2.4,50
        - [2]: 2.5,50
        - [2]: 2.6,50
        - [2]: 2.7,50
        - [2]: 2.8000000000000003,50
        - [2]: 2.9,50
        - [2]: 3,50
        - [2]: 3.1,50
        - [2]: 3.2,50
        - [2]: 3.3000000000000003,50
        - [2]: 3.4,50
        - [2]: 3.5,50
        - [2]: 3.6,50
        - [2]: 3.7,50
        - [2]: 3.8000000000000003,50
        - [2]: 3.9,50
        - [2]: 4,50
```

### 正の抵抗のエネルギー

```toon
spatial:
  title: 正の抵抗のエネルギー
  x_title: t / s
  y_title: E(t) / J
  anchors:
    "始め"[2]: 0,50
    "終わり"[2]: 4,10.094825899732777
  elements[1]:
    - type: polyline
      name: energy
      points[41]:
        - [2]: 0,50
        - [2]: 0.1,48.03947195761611
        - [2]: 0.2,46.15581731933173
        - [2]: 0.3,44.34602183585782
        - [2]: 0.4,42.607189448310514
        - [2]: 0.5,40.936537653898974
        - [2]: 0.6,39.33139305332756
        - [2]: 0.7000000000000001,37.78918707278615
        - [2]: 0.8,36.3074518536844
        - [2]: 0.9,34.88381630355142
        - [2]: 1,33.51600230178187
        - [2]: 1.1,32.201821054157
        - [2]: 1.2,30.939169590306996
        - [2]: 1.3,29.726027398509675
        - [2]: 1.4000000000000001,28.560453192440708
        - [2]: 1.5,27.440581804701267
        - [2]: 1.6,26.364621202152392
        - [2]: 1.7,25.330849618279444
        - [2]: 1.8,24.337612797998567
        - [2]: 1.9000000000000001,23.383321350495436
        - [2]: 2,22.46644820586104
        - [2]: 2.1,21.58552617145395
        - [2]: 2.2,20.739145584079015
        - [2]: 2.3000000000000003,19.92595205422568
        - [2]: 2.4,19.14464429875557
        - [2]: 2.5,18.393972058572093
        - [2]: 2.6,17.67273409793898
        - [2]: 2.7,16.97977628224695
        - [2]: 2.8000000000000003,16.313989731151963
        - [2]: 2.9,15.674309044130256
        - [2]: 3,15.059710595610099
        - [2]: 3.1,14.469210896952529
        - [2]: 3.2,13.901865022659708
        - [2]: 3.3000000000000003,13.356765098292529
        - [2]: 3.4,12.833038847677804
        - [2]: 3.5,12.329848197080342
        - [2]: 3.6,11.8463879341061
        - [2]: 3.7,11.381884419190646
        - [2]: 3.8000000000000003,10.935594347610746
        - [2]: 3.9,10.506803560038255
        - [2]: 4,10.094825899732777
```

### 四枚のカード

```toon
"card-board":
  title: 回転抵抗の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: ode
      title: 方程式
      lines[3]:
        - text: I dω/dt = -b ω
        - text: RK4 離散
        - text: 閉形式は SSIS
          tone: tip
      badge: ω
    - id: vacuum
      title: b = 0
      lines[3]:
        - text: ω 一定
        - text: E 一定
        - text: 真空
          tone: tip
      badge: "0"
    - id: decay
      title: b > 0
      lines[3]:
        - text: エネルギー減少
        - text: 閉形式に近い
        - text: 正の抵抗
          tone: tip
      badge: ↓
    - id: claims
      title: 非主張
      lines[3]:
        - text: 強風は真空ではない
        - text: 螺旋は止めない
        - text: 静止
          tone: tip
      badge: ≠
  columns: 2
  caption: "真空と正の抵抗を静止で残す。回転の再生は書かない。theme: auto は Pages 側。"
  tags[3]: 回転抵抗,剛体ロータ,静止投影
```

### 手送りレッスン

```toon
frames:
  title: 回転抵抗（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 方程式
      checklist:
        sections[1]:
          - heading: 01 方程式
            items[2]{label,state}:
              I dω/dt = -b ω,info
              線形の回転抵抗。駆動振動子・スピン歳差・回転直線機構とは別。,info
    - label: 02 真空
      checklist:
        sections[1]:
          - heading: 02 真空
            items[2]{label,state}:
              b = 0 なら ω とエネルギーは一定,info
              述べた許容内で受け入れる。,info
    - label: 03 正の抵抗
      checklist:
        sections[1]:
          - heading: 03 正の抵抗
            items[2]{label,state}:
              b > 0 ならエネルギーは減る,info
              離散エネルギーは E0 exp(-2 (b/I) t) に近い。,info
    - label: 04 非主張
      checklist:
        sections[1]:
          - heading: 04 非主張
            items[2]{label,state}:
              強い風は真空極限ではない,info
              黄金螺旋は減衰を止めない。,info
```

### 同一時刻の表

```toon
frames:
  title: 回転抵抗（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 方程式
      checklist:
        sections[1]:
          - heading: 01 方程式
            items[2]{label,state}:
              I dω/dt = -b ω,info
              線形の回転抵抗。駆動振動子・スピン歳差・回転直線機構とは別。,info
    - label: 02 真空
      checklist:
        sections[1]:
          - heading: 02 真空
            items[2]{label,state}:
              b = 0 なら ω とエネルギーは一定,info
              述べた許容内で受け入れる。,info
    - label: 03 正の抵抗
      checklist:
        sections[1]:
          - heading: 03 正の抵抗
            items[2]{label,state}:
              b > 0 ならエネルギーは減る,info
              離散エネルギーは E0 exp(-2 (b/I) t) に近い。,info
    - label: 04 非主張
      checklist:
        sections[1]:
          - heading: 04 非主張
            items[2]{label,state}:
              強い風は真空極限ではない,info
              黄金螺旋は減衰を止めない。,info
```

### 静止表

```toon
frames:
  title: 回転抵抗の静止表
  numbered: false
  guide: true
  frames[2]:
    - label: 真空
      checklist:
        sections[1]:
          - heading: 真空
            items[3]{label,state}:
              b / N·m·s  0.0,info
              終わりの ω / rad·s⁻¹  10.0,info
              終わりの E / J  50.0,info
    - label: 正の抵抗
      checklist:
        sections[1]:
          - heading: 正の抵抗
            items[3]{label,state}:
              b / N·m·s  0.2,info
              終わりの ω / rad·s⁻¹  4.493289641172217,info
              終わりの E / J  10.094825899732777,info
```

### 真空と正の抵抗

```toon
compare:
  title: 真空と正の回転抵抗
  sides[2]:
    - label: b = 0
      body:
        checklist:
          sections[1]:
            - heading: b = 0
              items[3]{label,state}:
                終わりの ω / rad·s⁻¹  10.0,info
                終わりの E / J  50.0,info
                E の相対誤差  0.0,info
      tone: info
      verdict: 一定
    - label: b > 0
      body:
        checklist:
          sections[1]:
            - heading: b > 0
              items[3]{label,state}:
                終わりの ω / rad·s⁻¹  4.493289641172217,info
                終わりの E / J  10.094825899732777,info
                E の相対誤差  4.553418896046522e-15,info
      tone: warning
      verdict: 減衰
  caption: 同じ I と ω0。左は b = 0、右は b > 0。強い風は左ではない。
```

### 受入 bento

```toon
bento:
  title: 回転抵抗の離散受入
  cards[3]:
    - id: vac_e
      label: 真空の終わりの E
      body:
        checklist:
          sections[1]:
            - heading: 真空の終わりの E（J）
              items[1]{label,state}:
                受入  50.0 J,info
      tone: accent
    - id: pos_e
      label: 正の抵抗の終わりの E
      body:
        checklist:
          sections[1]:
            - heading: 正の抵抗の終わりの E（J）
              items[1]{label,state}:
                受入  10.094825899732777 J,info
    - id: rel
      label: 正の抵抗の相対誤差
      body:
        checklist:
          sections[1]:
            - heading: 正の抵抗の相対誤差
              items[1]{label,state}:
                受入  4.553418896046522e-15,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotational_drag
python -m unittest discover -s tests -p 'test_rotational_drag.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
