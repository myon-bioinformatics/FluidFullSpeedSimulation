# 負のポアソン比の離散圧縮（静止投影）

短い動画 [負のポアソン比](https://x.com/gijutsu_himitsu/status/2134481749577249249)
から、**静止で検査できる主張だけ**を取る。三つの格子を同じだけ押し、一つは横に広がり、
一つはほとんど変わらず、一つは細る。画面の文言は横の変化÷縦の変化。工学の ν は
SSIS `poisson_ratio_reference` の −ε_横/ε_縦。細ると工学 ν は負。
論文の −2.711 と −1.897、データ数 965,736 は外部ラベルであり、この模型の結果ではない。
965,736 件の探索は再実行しない。キャプションの 3D 印刷は動画に無い。
アニメーションエンジンや中割は置かない。

## 数値受け入れ

標識した 2D 模型格子を同じ圧縮ひずみで離散に押す。菱形は広がり、正方格子は幅がほぼ変わらず、
回転する正方形は細る。これは離散の模型受入であり、論文探索の再現ではない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 広がる格子の印刷比 | -0.694416941667 |
| ほぼ不変の印刷比 | 0 |
| 細る格子の印刷比 | 1 |
| 広がる格子の工学 ν | 0.52081270625 |
| ほぼ不変の工学 ν | 0 |
| 細る格子の工学 ν | -1 |
| 広がるを受け入れ | true |
| ほぼ不変を受け入れ | true |
| 細るを受け入れ | true |
| 同じ圧縮ひずみ | true |
| 論文値 −2.711 | -2.711 |
| 論文値 −1.897 | -1.897 |
| 論文データ数 | 965,736 |
| 論文値は模型結果か | false |
| 探索を再実行したか | false |
| 動画に 3D 印刷があるか | false |
<!-- /errors -->

差は離散標本の丸めである。論文値は外部ラベルとして残す。

## 計算条件

- 菱形: 辺 1、静止高さ 1.2
- 正方格子: 幅 1.6、高さ 1.2
- 回転正方形: 辺 1、静止角 25°
- 圧縮ひずみ 0.10、分割 4
- 観測は既存格子点のみ

### 五枚

- **01 定義**: 印刷するポアソン比は横の変化 ÷ 縦の変化 / 同じ圧縮ひずみで三つの標識模型を押す。
- **02 広がる**: 菱形格子は縦を縮めると横が広がる / 印刷比は負。論文値の再現ではない。
- **03 ほぼ不変**: 正方格子は幅を固定した模型 / 横変化は文書化した格子では 0。
- **04 細る**: 回転する正方形は縦と横が一緒に縮む / 広がる格子と細る格子を静止で比べる。
- **05 外部ラベル**: 論文値 −2.711 と −1.897、データ数 965,736 は外部ラベル / 探索は再実行しない。3D 印刷は動画に無い。

[計算コード](../fluidlib/negative_poisson_sim.py)

## 静止投影（アニメーションなし）

五枚は番号付き `card-board` と手送り `guide`、幅の標本は `spatial`、静止表は `state_frames`、広がると細るは `compare`、同一時刻は `tabs`、論文ラベルは `bento` で残す。変形の再生や GIF 系列は書かない。theme: auto は Pages 側。

### 幅の標本

```toon
spatial:
  title: 三格子の幅（離散圧縮）
  x_title: 圧縮ステップ
  y_title: 幅
  anchors:
    "widen始点"[2]: 0,1.6
    "thin終点"[2]: 4,1.1960334438996143
  elements[3]:
    - type: polyline
      name: widen
      points[5]:
        - [2]: 0,1.6
        - [2]: 1,1.6220665830970071
        - [2]: 2,1.6432893841317178
        - [2]: 3,1.6637006942355947
        - [2]: 4,1.683330033000065
    - type: polyline
      name: barely
      points[5]:
        - [2]: 0,1.6
        - [2]: 1,1.6
        - [2]: 2,1.6
        - [2]: 3,1.6
        - [2]: 4,1.6
    - type: polyline
      name: thin
      points[5]:
        - [2]: 0,1.3289260487773493
        - [2]: 1,1.2957028975579155
        - [2]: 2,1.2624797463384816
        - [2]: 3,1.2292565951190482
        - [2]: 4,1.1960334438996143
```

### 五枚のカード

```toon
"card-board":
  title: 負のポアソン比の五枚
  numbered: true
  layout: grid
  cards[5]:
    - id: def
      title: 定義
      lines[3]:
        - text: 横÷縦
        - text: 同じひずみ
        - text: 印刷の約束
          tone: tip
      badge: ΔW/ΔH
    - id: widen
      title: 広がる
      lines[3]:
        - text: 縦圧縮
        - text: 幅が増える
        - text: 模型
          tone: tip
      badge: 菱形
    - id: barely
      title: ほぼ不変
      lines[3]:
        - text: 幅固定
        - text: 横変化 0
        - text: 模型
          tone: tip
      badge: 正方
    - id: thin
      title: 細る
      lines[3]:
        - text: 縦も横も縮む
        - text: 広がると対比
        - text: 模型
          tone: tip
      badge: 回転
    - id: paper
      title: 論文値
      lines[3]:
        - text: −2.711 / −1.897
        - text: "965,736"
        - text: 模型結果ではない
          tone: tip
      badge: 外部
  columns: 2
  caption: "五枚を静止カードに並べた。変形の再生も 3D 印刷も書かない。theme: auto は Pages 側。"
  tags[3]: ポアソン比,格子,静止投影
  legend[2]{key,label,tone,mark}:
    model,模型,info,◇
    paper,外部,success,※
```

### 手送りレッスン

```toon
frames:
  title: 負のポアソン比の離散圧縮（静止）
  numbered: false
  guide: true
  frames[5]:
    - label: 01 定義
      checklist:
        sections[1]:
          - heading: 01 定義
            items[2]{label,state}:
              印刷するポアソン比は横の変化 ÷ 縦の変化,info
              同じ圧縮ひずみで三つの標識模型を押す。,info
    - label: 02 広がる
      checklist:
        sections[1]:
          - heading: 02 広がる
            items[2]{label,state}:
              菱形格子は縦を縮めると横が広がる,info
              印刷比は負。論文値の再現ではない。,info
    - label: 03 ほぼ不変
      checklist:
        sections[1]:
          - heading: 03 ほぼ不変
            items[2]{label,state}:
              正方格子は幅を固定した模型,info
              横変化は文書化した格子では 0。,info
    - label: 04 細る
      checklist:
        sections[1]:
          - heading: 04 細る
            items[2]{label,state}:
              回転する正方形は縦と横が一緒に縮む,info
              広がる格子と細る格子を静止で比べる。,info
    - label: 05 外部ラベル
      checklist:
        sections[1]:
          - heading: 05 外部ラベル
            items[2]{label,state}:
              "論文値 −2.711 と −1.897、データ数 965,736 は外部ラベル",info
              探索は再実行しない。3D 印刷は動画に無い。,info
```

### 同一時刻の表

```toon
frames:
  title: 負のポアソン比の離散圧縮（静止）
  numbered: false
  tabs: true
  frames[5]:
    - label: 01 定義
      checklist:
        sections[1]:
          - heading: 01 定義
            items[2]{label,state}:
              印刷するポアソン比は横の変化 ÷ 縦の変化,info
              同じ圧縮ひずみで三つの標識模型を押す。,info
    - label: 02 広がる
      checklist:
        sections[1]:
          - heading: 02 広がる
            items[2]{label,state}:
              菱形格子は縦を縮めると横が広がる,info
              印刷比は負。論文値の再現ではない。,info
    - label: 03 ほぼ不変
      checklist:
        sections[1]:
          - heading: 03 ほぼ不変
            items[2]{label,state}:
              正方格子は幅を固定した模型,info
              横変化は文書化した格子では 0。,info
    - label: 04 細る
      checklist:
        sections[1]:
          - heading: 04 細る
            items[2]{label,state}:
              回転する正方形は縦と横が一緒に縮む,info
              広がる格子と細る格子を静止で比べる。,info
    - label: 05 外部ラベル
      checklist:
        sections[1]:
          - heading: 05 外部ラベル
            items[2]{label,state}:
              "論文値 −2.711 と −1.897、データ数 965,736 は外部ラベル",info
              探索は再実行しない。3D 印刷は動画に無い。,info
```

### 静止表

```toon
frames:
  title: 負のポアソン比の静止表
  numbered: false
  guide: true
  frames[3]:
    - label: 広がる
      checklist:
        sections[1]:
          - heading: 広がる
            items[3]{label,state}:
              幅  1.683330033000065,info
              印刷比  -0.6944169416672074,info
              論文A  -2.711,info
    - label: ほぼ不変
      checklist:
        sections[1]:
          - heading: ほぼ不変
            items[3]{label,state}:
              幅  1.6,info
              印刷比  0.0,info
              論文A  -2.711,info
    - label: 細る
      checklist:
        sections[1]:
          - heading: 細る
            items[3]{label,state}:
              幅  1.1960334438996143,info
              印刷比  1.0000000000000018,info
              論文A  -2.711,info
```

### 広がると細る

```toon
compare:
  title: 広がると細る
  sides[2]:
    - label: 広がる格子
      body:
        checklist:
          sections[1]:
            - heading: 広がる格子
              items[3]{label,state}:
                ΔW  0.08333003300006481,info
                ΔH  -0.11999999999999988,info
                工学ν  0.5208127062504055,info
      tone: info
      verdict: 幅が増える
    - label: 細る格子
      body:
        checklist:
          sections[1]:
            - heading: 細る格子
              items[3]{label,state}:
                ΔW  -0.13289260487773502,info
                ΔH  -0.1328926048777348,info
                工学ν  -1.0000000000000018,info
      tone: success
      verdict: 幅が減る
  caption: 同じ圧縮ひずみ。印刷比は横変化÷縦変化。論文値ではない。
```

### 論文ラベル bento

```toon
bento:
  title: 模型比と論文ラベル
  cards[3]:
    - id: widen
      label: 広がる印刷比
      body:
        checklist:
          sections[1]:
            - heading: 広がる印刷比
              items[1]{label,state}:
                受入  -0.6944169416672074,info
      tone: accent
    - id: thin
      label: 細る印刷比
      body:
        checklist:
          sections[1]:
            - heading: 細る印刷比
              items[1]{label,state}:
                受入  1.0000000000000018,info
    - id: paper
      label: 論文ラベル −2.711
      body:
        checklist:
          sections[1]:
            - heading: 論文ラベル −2.711
              items[1]{label,state}:
                受入  -2.711,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.negative_poisson
python -m unittest discover -s tests -p 'test_negative_poisson.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
