# 回転だけで直線を描く（静止投影）

Oldham・シザーリフト・Hoeken・Cardan の四機構を、同期ループではなく静止カードと端点コマで残す。
純数学の直径恒等式は Aoi、物理パラメータの閉形式は SciSeqInfSuites。

## 機構一覧

- **オルダム継手** (`oldham`): Oldham coupling (cross-slider) — 中間盤が十字に滑る
- **シザーリフト** (`scissor`): Scissor lift / lazy tong — 高所作業台・昇降
- **ホーケンの直線機構** (`hoeken`): Hoeken straight-line linkage — 歩行機構の足先
- **カルダン歯車** (`cardan`): Cardan gear (hypocycloid R/2) — 数学命題は Aoi Cardan

## 端点の受け入れ（例: Cardan）

| 状態 | 転がり角 / rad | x / m | 直径ずれ / m |
|:---|---:|---:|---:|
| 左端 | 3.1416 | -1.0000 | 0.000e+00 |
| 右端 | 0.0000 | 1.0000 | 0.000e+00 |

円周標本の最大直径ずれ: `0.000e+00`（目標 `< 1e-12`）。

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/rotation_line_mechanisms_sim.py)

## 静止投影（アニメーションなし）

四機構は番号付き `card-board`、格子／縦並びは `card_board_layout_compare_records`、端点は手送り `guide` の `state_frames` で残す。同期ハイライトや中割りは書かない。

### 四枚ポスター

```toon
"card-board":
  title: 回転だけで直線を描く四枚
  numbered: true
  layout: grid
  cards[4]:
    - id: oldham
      title: オルダム継手
      lines[3]:
        - text: Oldham coupling (cross-slider)
        - text: "平行軸のずれ → 1:1 等速伝達"
        - text: 中間盤が十字に滑る
          tone: tip
      badge: Oldham
    - id: scissor
      title: シザーリフト
      lines[3]:
        - text: Scissor lift / lazy tong
        - text: 開角 → 高さ（回転なしの伸縮）
        - text: 高所作業台・昇降
          tone: tip
      badge: Scissor
    - id: hoeken
      title: ホーケンの直線機構
      lines[3]:
        - text: Hoeken straight-line linkage
        - text: クランク回転 → ほぼ直線の往復
        - text: 歩行機構の足先
          tone: tip
      badge: Hoeken
    - id: cardan
      title: カルダン歯車
      lines[3]:
        - text: Cardan gear (hypocycloid R/2)
        - text: 純回転 → 直径上の完全な直線
        - text: 数学命題は Aoi Cardan
          tone: tip
      badge: Cardan
  columns: 2
  caption: 同期ループの四枚を静止カードに並べた。中割りや再生は書かない。
  tags[2]: 機構学,回転→直線
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    slide,滑り,warning,＝
    point,追跡点,success,●
  groups[2]:
    - label: 継手・伸縮
      ids[2]: oldham,scissor
    - label: 直線機構
      ids[2]: hoeken,cardan
```

### 格子と縦並び

```toon
"card-board":
  title: 回転だけで直線を描く四枚（格子）
  numbered: true
  layout: grid
  cards[4]:
    - id: oldham
      title: オルダム継手
      lines[3]:
        - text: Oldham coupling (cross-slider)
        - text: "平行軸のずれ → 1:1 等速伝達"
        - text: 中間盤が十字に滑る
          tone: tip
      badge: Oldham
    - id: scissor
      title: シザーリフト
      lines[3]:
        - text: Scissor lift / lazy tong
        - text: 開角 → 高さ（回転なしの伸縮）
        - text: 高所作業台・昇降
          tone: tip
      badge: Scissor
    - id: hoeken
      title: ホーケンの直線機構
      lines[3]:
        - text: Hoeken straight-line linkage
        - text: クランク回転 → ほぼ直線の往復
        - text: 歩行機構の足先
          tone: tip
      badge: Hoeken
    - id: cardan
      title: カルダン歯車
      lines[3]:
        - text: Cardan gear (hypocycloid R/2)
        - text: 純回転 → 直径上の完全な直線
        - text: 数学命題は Aoi Cardan
          tone: tip
      badge: Cardan
  columns: 2
  caption: 格子と縦並びを両方残す。モーフしない。
  tags[2]: 機構学,回転→直線
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    slide,滑り,warning,＝
    point,追跡点,success,●
  groups[2]:
    - label: 継手・伸縮
      ids[2]: oldham,scissor
    - label: 直線機構
      ids[2]: hoeken,cardan
```
```toon
"card-board":
  title: 回転だけで直線を描く四枚（縦並び）
  numbered: true
  layout: rows
  cards[4]:
    - id: oldham
      title: オルダム継手
      lines[3]:
        - text: Oldham coupling (cross-slider)
        - text: "平行軸のずれ → 1:1 等速伝達"
        - text: 中間盤が十字に滑る
          tone: tip
      badge: Oldham
    - id: scissor
      title: シザーリフト
      lines[3]:
        - text: Scissor lift / lazy tong
        - text: 開角 → 高さ（回転なしの伸縮）
        - text: 高所作業台・昇降
          tone: tip
      badge: Scissor
    - id: hoeken
      title: ホーケンの直線機構
      lines[3]:
        - text: Hoeken straight-line linkage
        - text: クランク回転 → ほぼ直線の往復
        - text: 歩行機構の足先
          tone: tip
      badge: Hoeken
    - id: cardan
      title: カルダン歯車
      lines[3]:
        - text: Cardan gear (hypocycloid R/2)
        - text: 純回転 → 直径上の完全な直線
        - text: 数学命題は Aoi Cardan
          tone: tip
      badge: Cardan
  caption: 格子と縦並びを両方残す。モーフしない。
  tags[2]: 機構学,回転→直線
  legend[4]{key,label,tone,mark}:
    link,可動リンク,info,◎
    frame,固定枠,neutral,＃
    slide,滑り,warning,＝
    point,追跡点,success,●
  groups[2]:
    - label: 継手・伸縮
      ids[2]: oldham,scissor
    - label: 直線機構
      ids[2]: hoeken,cardan
```

### 端点コマ

```toon
frames:
  title: Oldham 継手の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 位相0
      checklist:
        sections[1]:
          - heading: 位相0
            items[3]{label,state}:
              入力角 / rad  0.0,info
              出力角 / rad  0.0,info
              中間半径 / m  0.025,info
    - label: 位相π/2
      checklist:
        sections[1]:
          - heading: 位相π/2
            items[3]{label,state}:
              入力角 / rad  1.5708,info
              出力角 / rad  1.5708,info
              中間半径 / m  0.025,info
```
```toon
frames:
  title: シザーリフトの端点
  numbered: false
  guide: true
  frames[2]:
    - label: 低い
      checklist:
        sections[1]:
          - heading: 低い
            items[3]{label,state}:
              開角 / rad  0.25,info
              高さ / m  0.3958,info
              底辺 / m  0.7751,info
    - label: 高い
      checklist:
        sections[1]:
          - heading: 高い
            items[3]{label,state}:
              開角 / rad  0.85,info
              高さ / m  1.202,info
              底辺 / m  0.528,info
```
```toon
frames:
  title: Hoeken の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 位相−
      checklist:
        sections[1]:
          - heading: 位相−
            items[3]{label,state}:
              クランク / rad  -0.4,info
              接点x / m  1.6038,info
              接点y / m  -1.4365,info
    - label: 位相＋
      checklist:
        sections[1]:
          - heading: 位相＋
            items[3]{label,state}:
              クランク / rad  0.4,info
              接点x / m  0.7777,info
              接点y / m  -0.8523,info
```
```toon
frames:
  title: Cardan の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 左端
      checklist:
        sections[1]:
          - heading: 左端
            items[3]{label,state}:
              転がり角 / rad  3.1416,info
              x / m  -1.0,info
              直径ずれ / m  0.0,info
    - label: 右端
      checklist:
        sections[1]:
          - heading: 右端
            items[3]{label,state}:
              転がり角 / rad  0.0,info
              x / m  1.0,info
              直径ずれ / m  0.0,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotation_line_mechanisms
python -m unittest discover -s tests -p 'test_rotation_line_mechanisms.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
