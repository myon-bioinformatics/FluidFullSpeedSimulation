# 球面の面積要素（静止投影）

図 [Differential Area of a Sphere](https://x.com/mathemetica/status/2133830257669246995)
から、**静止で検査できる主張だけ**を取る。印刷パッチの辺は r dθ と r sin θ dφ、
dA = r² sin θ dθ dφ。述べた半径で面積要素を離散格子に足し、4 π r² へ近づくことを受け入れる。
これは幾何の静止であり、アニメーションではない。閉形式の正本は SSIS
`sphere_surface_element_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた半径 | 1 |
| 離散面積 | 12.5703589329 |
| 閉形式 4πr² | 12.5663706144 |
| 相対誤差 | 3.174e-04 |
| 面積を受け入れ | true |
| アニメーションしたか | false |
<!-- /errors -->

差は中点格子の丸めであり、連続極限の証明ではない。

## 計算条件

- 半径 r = 1
- θ 分割 36、φ 分割 72
- 中点で SSIS `spherical_area_element` を足す
- 観測は既存格子点のみ

### 四枚

- **01 辺**: 極方向の辺は r dθ、方位方向の辺は r sin θ dφ / 印刷されたパッチの二辺。球は回さない。
- **02 面積要素**: dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ / 閉形式の正本は SSIS sphere_surface_element_reference。
- **03 離散和**: 述べた半径で dA を (θ, φ) 格子に足す / 和は 4 π r² に近づく。連続極限の証明ではない。
- **04 表面積分**: 定数 f なら ∫∫ f dA = 4 π r² f / 印刷の積分表示はラベル。アニメーションはしない。

[計算コード](../fluidlib/sphere_area_element_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、帯面積は `spatial`、静止表は `state_frames`、離散と閉形式は `compare`、同一時刻は `tabs`、面積は `bento` で残す。球の回転は書かない。theme: auto は Pages 側。

### 極方向の帯面積

```toon
spatial:
  title: 球面帯の離散面積
  x_title: θ / rad
  y_title: band area
  anchors:
    "赤道付近"[2]: 1.6144295580947547,0.5477894847013767
    "閉形式全面積"[2]: 0,12.566370614359172
  elements[1]:
    - type: polyline
      name: band_area
      points[36]:
        - [2]: 0.04363323129985824,0.023917005417430102
        - [2]: 0.1308996938995747,0.0715689933995809
        - [2]: 0.2181661564992912,0.11867629812742139
        - [2]: 0.30543261909900765,0.1648804045678041
        - [2]: 0.39269908169872414,0.20982967157191504
        - [2]: 0.4799655442984406,0.2531820080767447
        - [2]: 0.5672320068981571,0.2946074766246333
        - [2]: 0.6544984694978736,0.33379080438655023
        - [2]: 0.74176493209759,0.37043378257868825
        - [2]: 0.8290313946973065,0.40425753601136927
        - [2]: 0.916297857297023,0.4350046454976295
        - [2]: 1.0035643198967394,0.46244110696866475
        - [2]: 1.0908307824964558,0.48635811238609555
        - [2]: 1.1780972450961724,0.5065736388972091
        - [2]: 1.2653637076958888,0.5229338341387908
        - [2]: 1.3526301702956054,0.5353141871464923
        - [2]: 1.4398966328953218,0.5436204759584659
        - [2]: 1.5271630954950384,0.5477894847013767
        - [2]: 1.6144295580947547,0.5477894847013767
        - [2]: 1.7016960206944713,0.5436204759584659
        - [2]: 1.7889624832941877,0.5353141871464923
        - [2]: 1.876228945893904,0.5229338341387908
        - [2]: 1.9634954084936207,0.5065736388972091
        - [2]: 2.050761871093337,0.48635811238609555
        - [2]: 2.1380283336930535,0.4624411069686649
        - [2]: 2.2252947962927703,0.4350046454976295
        - [2]: 2.3125612588924866,0.40425753601136927
        - [2]: 2.399827721492203,0.37043378257868825
        - [2]: 2.4870941840919194,0.333790804386551
        - [2]: 2.574360646691636,0.29460747662463355
        - [2]: 2.6616271092913526,0.2531820080767447
        - [2]: 2.748893571891069,0.20982967157191504
        - [2]: 2.8361600344907854,0.1648804045678041
        - [2]: 2.9234264970905017,0.11867629812742145
        - [2]: 3.0106929596902186,0.0715689933995809
        - [2]: 3.097959422289935,0.023917005417430158
```

### 四枚のカード

```toon
"card-board":
  title: 球面面積要素の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: sides
      title: 二辺
      lines[3]:
        - text: r dθ
        - text: r sin θ dφ
        - text: 印刷パッチ
          tone: tip
      badge: 辺
    - id: element
      title: 面積要素
      lines[3]:
        - text: r² sin θ dθ dφ
        - text: SSIS 閉形式
        - text: 幾何の静止
          tone: tip
      badge: dA
    - id: sum
      title: 離散和
      lines[3]:
        - text: 述べた半径
        - text: 4 π r² へ
        - text: 格子和
          tone: tip
      badge: Σ
    - id: integral
      title: 表面積分
      lines[3]:
        - text: 定数 f
        - text: 4 π r² f
        - text: 球は回さない
          tone: tip
      badge: ∫
  columns: 2
  caption: "印刷パッチを静止カードに並べた。球の回転や GIF は書かない。theme: auto は Pages 側。"
  tags[3]: 球面,面積要素,静止投影
```

### 手送りレッスン

```toon
frames:
  title: 球面の面積要素（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 辺
      checklist:
        sections[1]:
          - heading: 01 辺
            items[2]{label,state}:
              極方向の辺は r dθ、方位方向の辺は r sin θ dφ,info
              印刷されたパッチの二辺。球は回さない。,info
    - label: 02 面積要素
      checklist:
        sections[1]:
          - heading: 02 面積要素
            items[2]{label,state}:
              dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ,info
              閉形式の正本は SSIS sphere_surface_element_reference。,info
    - label: 03 離散和
      checklist:
        sections[1]:
          - heading: 03 離散和
            items[2]{label,state}:
              "述べた半径で dA を (θ, φ) 格子に足す",info
              和は 4 π r² に近づく。連続極限の証明ではない。,info
    - label: 04 表面積分
      checklist:
        sections[1]:
          - heading: 04 表面積分
            items[2]{label,state}:
              定数 f なら ∫∫ f dA = 4 π r² f,info
              印刷の積分表示はラベル。アニメーションはしない。,info
```

### 同一時刻の表

```toon
frames:
  title: 球面の面積要素（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 辺
      checklist:
        sections[1]:
          - heading: 01 辺
            items[2]{label,state}:
              極方向の辺は r dθ、方位方向の辺は r sin θ dφ,info
              印刷されたパッチの二辺。球は回さない。,info
    - label: 02 面積要素
      checklist:
        sections[1]:
          - heading: 02 面積要素
            items[2]{label,state}:
              dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ,info
              閉形式の正本は SSIS sphere_surface_element_reference。,info
    - label: 03 離散和
      checklist:
        sections[1]:
          - heading: 03 離散和
            items[2]{label,state}:
              "述べた半径で dA を (θ, φ) 格子に足す",info
              和は 4 π r² に近づく。連続極限の証明ではない。,info
    - label: 04 表面積分
      checklist:
        sections[1]:
          - heading: 04 表面積分
            items[2]{label,state}:
              定数 f なら ∫∫ f dA = 4 π r² f,info
              印刷の積分表示はラベル。アニメーションはしない。,info
```

### 静止表

```toon
frames:
  title: 球面パッチの静止表
  numbered: false
  guide: true
  frames[2]:
    - label: 極付近
      checklist:
        sections[1]:
          - heading: 極付近
            items[3]{label,state}:
              θ / rad  0.04363323129985824,info
              帯面積  0.023917005417430102,info
              平行辺  0.043619387365336,info
    - label: 赤道付近
      checklist:
        sections[1]:
          - heading: 赤道付近
            items[3]{label,state}:
              θ / rad  1.6144295580947547,info
              帯面積  0.5477894847013767,info
              平行辺  0.9990482215818578,info
```

### 離散と閉形式

```toon
compare:
  title: 離散和と閉形式面積
  sides[2]:
    - label: 離散和
      body:
        checklist:
          sections[1]:
            - heading: 離散和
              items[3]{label,state}:
                半径  1.0,info
                離散面積  12.570358932913729,info
                相対誤差  0.00031738030629140405,info
      tone: info
      verdict: 4 π r² へ
    - label: 閉形式
      body:
        checklist:
          sections[1]:
            - heading: 閉形式
              items[3]{label,state}:
                半径  1.0,info
                閉形式面積  12.566370614359172,info
                相対誤差  0.0,info
      tone: success
      verdict: 4 π r²
  caption: 同じ述べた半径。左は dA の格子和、右は SSIS の 4 π r²。
```

### 面積 bento

```toon
bento:
  title: 面積の離散受入
  cards[3]:
    - id: discrete
      label: 離散面積
      body:
        checklist:
          sections[1]:
            - heading: 離散面積
              items[1]{label,state}:
                受入  12.570358932913729,info
      tone: accent
    - id: closed
      label: 閉形式 4πr²
      body:
        checklist:
          sections[1]:
            - heading: 閉形式 4πr²
              items[1]{label,state}:
                受入  12.566370614359172,info
    - id: rel
      label: 相対誤差
      body:
        checklist:
          sections[1]:
            - heading: 相対誤差
              items[1]{label,state}:
                受入  0.00031738030629140405,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.sphere_area_element
python -m unittest discover -s tests -p 'test_sphere_area_element.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
