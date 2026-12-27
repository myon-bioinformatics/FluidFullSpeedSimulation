# 古典機構の四枚（静止投影）

交叉臂の調速器、扇形歯車とラック、踏板クランク、差動秤の四機構を、
同期ループのギャラリーではなく静止カードと端点コマで残す。

## 機構一覧

- **交叉臂离心调速器** (`governor`): Crossed-arm centrifugal governor — 蒸気機関・旧い原動機の定速
- **扇形齿轮齿条曲柄盘** (`sector`): Crank-disk with toothed sector and rack — 旋盤送り・昇降送り
- **脚踏曲柄飞轮** (`treadle`): Crank with treadle — ミシン・足踏み砥石
- **差动称重梁** (`balance`): Differential weighing beam — てこ秤・配合秤

## 端点の受け入れ（例: 調速器）

| 状態 | θ / rad | スリーブ高さ / m | ボール半径 / m |
|:---|---:|---:|---:|
| 内寄せ | 0.1500 | 0.4112 | 0.1494 |
| 外開き | 0.8500 | 0.7400 | 0.7513 |

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/classical_mechanisms_sim.py)

## 静止投影（アニメーションなし）

四機構は番号付き `card-board`、格子／縦並びは `card_board_layout_compare_records`、端点は手送り `guide` の `state_frames` で残す。同期ハイライトや中割りは書かない。

### 四枚ポスター

```toon
"card-board":
  title: 古典機構の四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: governor
      title: 交叉臂离心调速器
      lines[3]:
        - text: Crossed-arm centrifugal governor
        - text: ボールが外へ → スリーブが上がる
        - text: 蒸気機関・旧い原動機の定速
          tone: tip
      badge: 調速
    - id: sector
      title: 扇形齿轮齿条曲柄盘
      lines[3]:
        - text: Crank-disk with toothed sector and rack
        - text: 回転 → 長い直線の往復
        - text: 旋盤送り・昇降送り
          tone: tip
      badge: 往復
    - id: treadle
      title: 脚踏曲柄飞轮
      lines[3]:
        - text: Crank with treadle
        - text: 上下の踏み → フライホイール回転
        - text: ミシン・足踏み砥石
          tone: tip
      badge: 踏板
    - id: balance
      title: 差动称重梁
      lines[3]:
        - text: Differential weighing beam
        - text: 滑りおもりでモーメントを合わせる
        - text: てこ秤・配合秤
          tone: tip
      badge: てこ
  columns: 2
  caption: 同期ループの四枚を静止カードに並べた。中割りや再生は書かない。
  tags[2]: 機構学,古典
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    weight,おもり,warning,●
    pivot,支点,success,＋
  groups[2]:
    - label: 回転⇔往復
      ids[3]: governor,sector,treadle
    - label: 釣り合い
      ids[1]: balance
```

### 格子と縦並び

```toon
"card-board":
  title: 古典機構の四枚（格子）
  numbered: true
  layout: grid
  cards[4]:
    - id: governor
      title: 交叉臂离心调速器
      lines[3]:
        - text: Crossed-arm centrifugal governor
        - text: ボールが外へ → スリーブが上がる
        - text: 蒸気機関・旧い原動機の定速
          tone: tip
      badge: 調速
    - id: sector
      title: 扇形齿轮齿条曲柄盘
      lines[3]:
        - text: Crank-disk with toothed sector and rack
        - text: 回転 → 長い直線の往復
        - text: 旋盤送り・昇降送り
          tone: tip
      badge: 往復
    - id: treadle
      title: 脚踏曲柄飞轮
      lines[3]:
        - text: Crank with treadle
        - text: 上下の踏み → フライホイール回転
        - text: ミシン・足踏み砥石
          tone: tip
      badge: 踏板
    - id: balance
      title: 差动称重梁
      lines[3]:
        - text: Differential weighing beam
        - text: 滑りおもりでモーメントを合わせる
        - text: てこ秤・配合秤
          tone: tip
      badge: てこ
  columns: 2
  caption: 格子と縦並びを両方残す。モーフしない。
  tags[2]: 機構学,古典
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    weight,おもり,warning,●
    pivot,支点,success,＋
  groups[2]:
    - label: 回転⇔往復
      ids[3]: governor,sector,treadle
    - label: 釣り合い
      ids[1]: balance
```
```toon
"card-board":
  title: 古典機構の四枚（縦並び）
  numbered: true
  layout: rows
  cards[4]:
    - id: governor
      title: 交叉臂离心调速器
      lines[3]:
        - text: Crossed-arm centrifugal governor
        - text: ボールが外へ → スリーブが上がる
        - text: 蒸気機関・旧い原動機の定速
          tone: tip
      badge: 調速
    - id: sector
      title: 扇形齿轮齿条曲柄盘
      lines[3]:
        - text: Crank-disk with toothed sector and rack
        - text: 回転 → 長い直線の往復
        - text: 旋盤送り・昇降送り
          tone: tip
      badge: 往復
    - id: treadle
      title: 脚踏曲柄飞轮
      lines[3]:
        - text: Crank with treadle
        - text: 上下の踏み → フライホイール回転
        - text: ミシン・足踏み砥石
          tone: tip
      badge: 踏板
    - id: balance
      title: 差动称重梁
      lines[3]:
        - text: Differential weighing beam
        - text: 滑りおもりでモーメントを合わせる
        - text: てこ秤・配合秤
          tone: tip
      badge: てこ
  caption: 格子と縦並びを両方残す。モーフしない。
  tags[2]: 機構学,古典
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    weight,おもり,warning,●
    pivot,支点,success,＋
  groups[2]:
    - label: 回転⇔往復
      ids[3]: governor,sector,treadle
    - label: 釣り合い
      ids[1]: balance
```

### 端点コマ

```toon
frames:
  title: 調速器の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 内寄せ
      checklist:
        sections[1]:
          - heading: 内寄せ
            items[3]{label,state}:
              θ / rad  0.15,info
              スリーブ高さ / m  0.4112,info
              ボール半径 / m  0.1494,info
    - label: 外開き
      checklist:
        sections[1]:
          - heading: 外開き
            items[3]{label,state}:
              θ / rad  0.85,info
              スリーブ高さ / m  0.74,info
              ボール半径 / m  0.7513,info
```
```toon
frames:
  title: 扇形歯車とラックの端点
  numbered: false
  guide: true
  frames[2]:
    - label: ラック左
      checklist:
        sections[1]:
          - heading: ラック左
            items[3]{label,state}:
              クランク / rad  -1.5708,info
              アーム / rad  -0.3178,info
              ラック / m  -0.2543,info
    - label: ラック右
      checklist:
        sections[1]:
          - heading: ラック右
            items[3]{label,state}:
              クランク / rad  1.5708,info
              アーム / rad  0.3178,info
              ラック / m  0.2543,info
```
```toon
frames:
  title: 踏板クランクの端点
  numbered: false
  guide: true
  frames[2]:
    - label: 踏込み
      checklist:
        sections[1]:
          - heading: 踏込み
            items[3]{label,state}:
              踏板 / rad  -0.35,info
              クランク / rad  -1.0299,info
              フライホイール / rad  -1.0299,info
    - label: 戻り
      checklist:
        sections[1]:
          - heading: 戻り
            items[3]{label,state}:
              踏板 / rad  0.35,info
              クランク / rad  1.0299,info
              フライホイール / rad  1.0299,info
```
```toon
frames:
  title: 差動秤の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 軽い荷
      checklist:
        sections[1]:
          - heading: 軽い荷
            items[3]{label,state}:
              荷重 / N  0.5,info
              おもり位置 / m  0.1,info
              モーメント / N·m  0.1,info
    - label: 重い荷
      checklist:
        sections[1]:
          - heading: 重い荷
            items[3]{label,state}:
              荷重 / N  2.0,info
              おもり位置 / m  0.4,info
              モーメント / N·m  0.4,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.classical_mechanisms
python -m unittest discover -s tests -p 'test_classical_mechanisms.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
