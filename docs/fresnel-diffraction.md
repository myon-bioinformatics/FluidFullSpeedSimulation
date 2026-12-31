# フレネル回折の離散強度（静止投影）

短い動画 [One spiral shapes road bends and light fringes](https://x.com/matheorems/status/2134241447981527490)
から、**静止で検査できる主張だけ**を取る。画面の強度は I = 1/2 |chord|²。第一峰の印刷は 1.37。
螺旋の端は Cornu 螺旋の眼。物理の強度閉形式は SSIS `fresnel_diffraction_reference`。
離散標本をその閉形式と比べ、強度曲線だけを静止で残す。螺旋は動かさない。

## 数値受け入れ

文書化した t 格子で (C(t), S(t)) を取り、弦の規則から標本強度を作る。SSIS の
`fresnel_knife_edge_intensity` と比べる。これは離散標本の照合であり、連続極限の証明ではない。
動画の 1.37 は表示ラベルであり、模型をその桁に合わせていない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 \|標本 − 閉形式\| | `< 1e-12` |
| 強度を受け入れ | true |
| 影の縁 I | 0.25 |
| 影の縁を受け入れ | true |
| 模型の第一峰 t | 1.217 |
| 模型の第一峰 I | 1.370442815 |
| 動画ラベル 1.37 | 1.37 |
| \|峰 − 動画 1.37\| | 4.428e-04 |
| 螺旋を動かしたか | false |
<!-- /errors -->

差は離散標本の丸めである。

## 計算条件

- t = −2, −1, 0, 0.5, 1.22, 2, 4, 8
- 強度の許容 1e-12
- 観測は既存格子点のみ
- 螺旋の再生はしない

### 四枚

- **01 螺旋**: C(t)+iS(t) = ∫_0^t exp(i π u² / 2) du / 極限は (1+i)/2。螺旋そのものは動かさない。
- **02 強度**: 画面の約束は I = 1/2 |chord|² / 弦は反対側の眼 (−1/2, −1/2) へ結ぶ。
- **03 影の縁**: 幾何学的な影の縁 t=0 では I=1/4 / 離散標本を SSIS 閉形式と比べる。
- **04 第一峰**: 照明側の最初の峰はおよそ 1.370 / 動画の印刷 1.37 は表示ラベルであり、模型をその桁に合わせていない。

[計算コード](../fluidlib/fresnel_diffraction_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、強度曲線は `spatial`、静止表は `state_frames`、標本と閉形式は `compare`、同一時刻は `tabs`、残差は `bento` で残す。螺旋の再生や GIF 系列は書かない。theme: auto は Pages 側。

### 強度曲線

```toon
spatial:
  title: フレネル回折の強度曲線
  x_title: t
  y_title: I = 1/2 |chord|²
  anchors:
    "影の縁"[2]: 0,0.25
    "標本終点"[2]: 8,0.9608077370752974
  elements[1]:
    - type: polyline
      name: intensity
      points[8]:
        - [2]: -2,0.01232831626286013
        - [2]: -1,0.04107612423001325
        - [2]: 0,0.25
        - [2]: 0.5,0.6518348916719516
        - [2]: 1.22,1.3704219781404343
        - [2]: 2,0.8439973996348259
        - [2]: 4,0.9221017903501032
        - [2]: 8,0.9608077370752974
```

### 四枚のカード

```toon
"card-board":
  title: フレネル回折の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: spiral
      title: 螺旋
      lines[3]:
        - text: Fresnel 積分
        - text: 極限 (1+i)/2
        - text: 静止
          tone: tip
      badge: C+iS
    - id: intensity
      title: 強度
      lines[3]:
        - text: 1/2 |chord|²
        - text: 反対側の眼
        - text: 閉形式は SSIS
          tone: tip
      badge: I
    - id: edge
      title: 影の縁
      lines[3]:
        - text: t=0
        - text: I=1/4
        - text: 離散標本
          tone: tip
      badge: 1/4
    - id: peak
      title: 第一峰
      lines[3]:
        - text: 動画ラベル
        - text: 模型は 1.370 付近
        - text: 合わせ込みなし
          tone: tip
      badge: "1.37"
  columns: 2
  caption: "四枚を静止カードに並べた。螺旋の再生は書かない。theme: auto は Pages 側。"
  tags[3]: フレネル,強度,静止投影
  legend[2]{key,label,tone,mark}:
    closed,閉形式,info,∫
    label,動画,success,※
```

### 手送りレッスン

```toon
frames:
  title: フレネル回折の離散強度（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 螺旋
      checklist:
        sections[1]:
          - heading: 01 螺旋
            items[2]{label,state}:
              C(t)+iS(t) = ∫_0^t exp(i π u² / 2) du,info
              極限は (1+i)/2。螺旋そのものは動かさない。,info
    - label: 02 強度
      checklist:
        sections[1]:
          - heading: 02 強度
            items[2]{label,state}:
              画面の約束は I = 1/2 |chord|²,info
              "弦は反対側の眼 (−1/2, −1/2) へ結ぶ。",info
    - label: 03 影の縁
      checklist:
        sections[1]:
          - heading: 03 影の縁
            items[2]{label,state}:
              幾何学的な影の縁 t=0 では I=1/4,info
              離散標本を SSIS 閉形式と比べる。,info
    - label: 04 第一峰
      checklist:
        sections[1]:
          - heading: 04 第一峰
            items[2]{label,state}:
              照明側の最初の峰はおよそ 1.370,info
              動画の印刷 1.37 は表示ラベルであり、模型をその桁に合わせていない。,info
```

### 同一時刻の表

```toon
frames:
  title: フレネル回折の離散強度（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 螺旋
      checklist:
        sections[1]:
          - heading: 01 螺旋
            items[2]{label,state}:
              C(t)+iS(t) = ∫_0^t exp(i π u² / 2) du,info
              極限は (1+i)/2。螺旋そのものは動かさない。,info
    - label: 02 強度
      checklist:
        sections[1]:
          - heading: 02 強度
            items[2]{label,state}:
              画面の約束は I = 1/2 |chord|²,info
              "弦は反対側の眼 (−1/2, −1/2) へ結ぶ。",info
    - label: 03 影の縁
      checklist:
        sections[1]:
          - heading: 03 影の縁
            items[2]{label,state}:
              幾何学的な影の縁 t=0 では I=1/4,info
              離散標本を SSIS 閉形式と比べる。,info
    - label: 04 第一峰
      checklist:
        sections[1]:
          - heading: 04 第一峰
            items[2]{label,state}:
              照明側の最初の峰はおよそ 1.370,info
              動画の印刷 1.37 は表示ラベルであり、模型をその桁に合わせていない。,info
```

### 静止表

```toon
frames:
  title: フレネル強度の静止表
  numbered: false
  guide: true
  frames[3]:
    - label: t=0
      checklist:
        sections[1]:
          - heading: t=0
            items[3]{label,state}:
              I  0.25,info
              標本  0.25,info
              動画峰  1.37,info
    - label: 峰付近
      checklist:
        sections[1]:
          - heading: 峰付近
            items[3]{label,state}:
              I  1.3704219781404343,info
              標本  1.3704219781404343,info
              動画峰  1.37,info
    - label: t=8
      checklist:
        sections[1]:
          - heading: t=8
            items[3]{label,state}:
              I  0.9608077370752974,info
              標本  0.9608077370752974,info
              動画峰  1.37,info
```

### 標本と閉形式

```toon
compare:
  title: 離散標本と閉形式
  sides[2]:
    - label: 離散標本
      body:
        checklist:
          sections[1]:
            - heading: 離散標本
              items[2]{label,state}:
                I  0.25,info
                t  0.0,info
      tone: info
      verdict: 1/2 |chord|²
    - label: SSIS 閉形式
      body:
        checklist:
          sections[1]:
            - heading: SSIS 閉形式
              items[2]{label,state}:
                I  0.25,info
                誤差  0.0,info
      tone: success
      verdict: 照合
  caption: t=0。弦の長さから作った標本と SSIS の強度閉形式を比べる。
```

### 残差 bento

```toon
bento:
  title: フレネル受入の残差
  cards[3]:
    - id: err
      label: 最大 |標本−閉形式|
      body:
        checklist:
          sections[1]:
            - heading: 最大 |標本−閉形式|
              items[1]{label,state}:
                受入  0.0,info
      tone: accent
    - id: edge
      label: 影の縁 I
      body:
        checklist:
          sections[1]:
            - heading: 影の縁 I
              items[1]{label,state}:
                受入  0.25,info
    - id: peak
      label: |峰 − 動画 1.37|
      body:
        checklist:
          sections[1]:
            - heading: |峰 − 動画 1.37|
              items[1]{label,state}:
                受入  0.00044281499528153745,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.fresnel_diffraction
python -m unittest discover -s tests -p 'test_fresnel_diffraction.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
