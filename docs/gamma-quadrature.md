# ガンマ関数の離散求積（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の求積と静止投影だけを置く。
> Aoi `main` にガンマ関数の命題フォルダはまだ無い。名前だけの再利用はしない。
> SSIS に Gamma モジュールは置かない。

短い動画 [Gamma](https://x.com/mathemetica/status/2134091357312709026)
から、**静止で検査できる主張だけ**を取る。∫ t^(z−1) e^(−t) dt をいくつかの正の実数 z で求積し、
`math.gamma` と比べる。Γ(n+1)=n! と Γ(1/2)≈√π を記録する。|Γ| の 3D アニメーションは置かない。

## 数値受け入れ

t = u² と置いて Γ(z) = 2 ∫_0^∞ u^(2z−1) e^(−u²) du とし、文書化した区間と分割の複合 Simpson で求積する。
これはオイラー積分の離散評価であり、連続極限の証明ではない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 \|求積 − math.gamma\| | `< 1e-12` |
| 求積を受け入れ | true |
| 求積の Γ(1/2) | 1.77245385091 |
| √π | 1.77245385091 |
| \|求積 Γ(1/2) − √π\| | `< 1e-12` |
| \|math.gamma(1/2) − √π\| | `< 1e-12` |
| 最大 \|Γ(n+1) − n!\| | `< 1e-12` |
| 最大 \|求積(n+1) − n!\| | 1.833e-12 |
| 階乗を受け入れ | true |
| 求積の許容 | 1.0e-10 |
| z=0.5 の求積 | 1.77245385091 |
| z=1.5 の求積 | 0.886226925453 |
| z=2.5 の求積 | 1.32934038818 |
| z=3.7 の求積 | 4.1706517838 |
<!-- /errors -->

### 静止表

| z | 求積 |
|:---|---:|
| 0.5 | 1.77245385091 |
| 1.5 | 0.886226925453 |
| 2.5 | 1.32934038818 |
| 3.7 | 4.1706517838 |

差は離散求積の丸めである。

## 計算条件

- z = 0.5, 1.5, 2.5, 3.7
- u の上限 8、分割 20000（偶数）
- 求積の許容 1e-10
- 階乗は n=1..5
- 観測は既存格子点のみ

### 四枚

- **01 積分**: Γ(z) = ∫_0^∞ t^(z−1) e^(−t) dt （z>0） / 数学の定義は Aoi。ここは離散求積だけ。
- **02 求積**: t = u² のあと複合 Simpson / 文書化した分割数で math.gamma と比べる。
- **03 半整数**: Γ(1/2) ≈ √π / 求積値と math.gamma(0.5) を同じ表に残す。
- **04 階乗**: Γ(n+1) = n! / n=1..5 を記録する。

[計算コード](../fluidlib/gamma_quadrature_sim.py)

## 静止投影（アニメーションなし）

四枚は番号付き `card-board` と手送り `guide`、求積標本は `spatial`、静止表は `state_frames`、求積と math.gamma は `compare`、同一時刻は `tabs`、残差は `bento` で残す。|Γ| の 3D や GIF 系列は書かない。theme: auto は Pages 側。

### 求積の標本

```toon
spatial:
  title: ガンマ積分の離散標本
  x_title: z
  y_title: ∫ t^(z−1) e^(−t) dt
  anchors:
    "始点"[2]: 0.5,1.7724538509054906
    "終点"[2]: 3.7,4.17065178379656
  elements[1]:
    - type: polyline
      name: quadrature
      points[4]:
        - [2]: 0.5,1.7724538509054906
        - [2]: 1.5,0.8862269254527387
        - [2]: 2.5,1.3293403881791173
        - [2]: 3.7,4.17065178379656
```

### 四枚のカード

```toon
"card-board":
  title: ガンマ求積の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: def
      title: 積分
      lines[3]:
        - text: t^(z−1) e^(−t)
        - text: z>0
        - text: 定義は Aoi
          tone: tip
      badge: Γ
    - id: quad
      title: 求積
      lines[3]:
        - text: t=u²
        - text: math.gamma と比較
        - text: SSIS なし
          tone: tip
      badge: Simpson
    - id: half
      title: Γ(1/2)
      lines[3]:
        - text: 半整数
        - text: 静止表
        - text: 3D なし
          tone: tip
      badge: √π
    - id: fact
      title: 階乗
      lines[3]:
        - text: Γ(n+1)=n!
        - text: n=1..5
        - text: 恒等式の記録
          tone: tip
      badge: n!
  columns: 2
  caption: "四枚を静止カードに並べた。|Γ| の 3D も GIF も書かない。theme: auto は Pages 側。"
  tags[3]: ガンマ,求積,静止投影
  legend[2]{key,label,tone,mark}:
    quad,求積,info,∫
    id,恒等,success,=
```

### 手送りレッスン

```toon
frames:
  title: ガンマ関数の離散求積（静止）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 積分
      checklist:
        sections[1]:
          - heading: 01 積分
            items[2]{label,state}:
              Γ(z) = ∫_0^∞ t^(z−1) e^(−t) dt （z>0）,info
              数学の定義は Aoi。ここは離散求積だけ。,info
    - label: 02 求積
      checklist:
        sections[1]:
          - heading: 02 求積
            items[2]{label,state}:
              t = u² のあと複合 Simpson,info
              文書化した分割数で math.gamma と比べる。,info
    - label: 03 半整数
      checklist:
        sections[1]:
          - heading: 03 半整数
            items[2]{label,state}:
              Γ(1/2) ≈ √π,info
              求積値と math.gamma(0.5) を同じ表に残す。,info
    - label: 04 階乗
      checklist:
        sections[1]:
          - heading: 04 階乗
            items[2]{label,state}:
              Γ(n+1) = n!,info
              n=1..5 を記録する。,info
```

### 同一時刻の表

```toon
frames:
  title: ガンマ関数の離散求積（静止）
  numbered: false
  tabs: true
  frames[4]:
    - label: 01 積分
      checklist:
        sections[1]:
          - heading: 01 積分
            items[2]{label,state}:
              Γ(z) = ∫_0^∞ t^(z−1) e^(−t) dt （z>0）,info
              数学の定義は Aoi。ここは離散求積だけ。,info
    - label: 02 求積
      checklist:
        sections[1]:
          - heading: 02 求積
            items[2]{label,state}:
              t = u² のあと複合 Simpson,info
              文書化した分割数で math.gamma と比べる。,info
    - label: 03 半整数
      checklist:
        sections[1]:
          - heading: 03 半整数
            items[2]{label,state}:
              Γ(1/2) ≈ √π,info
              求積値と math.gamma(0.5) を同じ表に残す。,info
    - label: 04 階乗
      checklist:
        sections[1]:
          - heading: 04 階乗
            items[2]{label,state}:
              Γ(n+1) = n!,info
              n=1..5 を記録する。,info
```

### 静止表

```toon
frames:
  title: ガンマ求積の静止表
  numbered: false
  guide: true
  frames[3]:
    - label: z=1/2
      checklist:
        sections[1]:
          - heading: z=1/2
            items[3]{label,state}:
              求積  1.7724538509054906,info
              math.gamma  1.7724538509055159,info
              √π  1.7724538509055159,info
    - label: Γ(2)=1!
      checklist:
        sections[1]:
          - heading: Γ(2)=1!
            items[3]{label,state}:
              求積  0.9999999999999919,info
              math.gamma  1.0,info
              √π  1.7724538509055159,info
    - label: z=3.7
      checklist:
        sections[1]:
          - heading: z=3.7
            items[3]{label,state}:
              求積  4.17065178379656,info
              math.gamma  4.170651783796603,info
              √π  1.7724538509055159,info
```

### 求積と math.gamma

```toon
compare:
  title: 求積と math.gamma
  sides[2]:
    - label: 離散求積
      body:
        checklist:
          sections[1]:
            - heading: 離散求積
              items[2]{label,state}:
                value  1.7724538509054906,info
                z  0.5,info
      tone: info
      verdict: ∫ の格子和
    - label: math.gamma
      body:
        checklist:
          sections[1]:
            - heading: math.gamma
              items[2]{label,state}:
                value  1.7724538509055159,info
                誤差  2.531308496145357e-14,info
      tone: success
      verdict: 照合
  caption: z=1/2。複合 Simpson の求積と標準ライブラリの math.gamma を比べる。
```

### 残差 bento

```toon
bento:
  title: ガンマ受入の残差
  cards[3]:
    - id: quad
      label: 最大 |求積−Γ|
      body:
        checklist:
          sections[1]:
            - heading: 最大 |求積−Γ|
              items[1]{label,state}:
                求積  4.263256414560601e-14,info
      tone: accent
    - id: half
      label: |Γ(1/2)−√π|
      body:
        checklist:
          sections[1]:
            - heading: |Γ(1/2)−√π|
              items[1]{label,state}:
                求積  2.531308496145357e-14,info
    - id: fact
      label: 最大 |Γ(n+1)−n!|
      body:
        checklist:
          sections[1]:
            - heading: 最大 |Γ(n+1)−n!|
              items[1]{label,state}:
                求積  0.0,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gamma_quadrature
python -m unittest discover -s tests -p 'test_gamma_quadrature.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
