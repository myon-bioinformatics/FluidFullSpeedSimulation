# テールゲート後流抗力の離散受入（静止投影）

荷台ゲート上げ/下げの粗い後流欠損を格子上で積分し、相対 ΔCd が正であることと SSIS の 2D/3D 帯を受け入れる。
格子結果は符号の受入用で、SciSeqInfSuites の 2D 閉形式や有限幅補正 3D と数値的に同等だとは扱わない。いずれも実車測定値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| Cd（上げ） | 0.280463 |
| Cd（下げ） | 0.454736 |
| 格子の相対 ΔCd（符号確認） | 0.621377 |
| SSIS 2D 閉形式の相対 ΔCd | 0.403509 |
| SSIS 有限幅補正 3D の相対 ΔCd | 0.073718 |

[計算コード](../fluidlib/pickup_bed_drag_sim.py)

## 静止投影（アニメーションなし）

### レッスン

```toon
frames:
  title: テールゲートと抗力
  numbered: false
  guide: true
  frames[4]:
    - label: 01 閉じた荷台
      checklist:
        sections[1]:
          - heading: 01 閉じた荷台
            items[2]{label,state}:
              テールゲート上げ → 荷台内に遅い渦、屋根流れが滑る,info
              後流コアが細い,info
    - label: 02 開けた荷台
      checklist:
        sections[1]:
          - heading: 02 開けた荷台
            items[2]{label,state}:
              テールゲート下げ → 流れが荷台へ潜り、後流が太い,info
              運動量欠損が増える,info
    - label: 03 2D と実車
      checklist:
        sections[1]:
          - heading: 03 2D と実車
            items[2]{label,state}:
              2D 制御体積は ΔCd を過大評価しがち（〜数十%）,info
              SSIS の有限幅補正 3D は参照帯 1–8%（実車測定ではない）,info
    - label: 04 離散受入
      checklist:
        sections[1]:
          - heading: 04 離散受入
            items[2]{label,state}:
              格子上の u(y) 欠損で符号だけを照合する,info
              CFD アニメや動画再生は置かない,info
```

### つくりかた

```toon
"card-board":
  title: 荷台後流のつくりかた
  numbered: true
  layout: grid
  cards[4]:
    - id: up
      title: ゲート上げ
      lines[3]:
        - text: 荷台内循環
        - text: 屋根流れが滑る
        - text: 細い後流
          tone: tip
      badge: 渦
    - id: down
      title: ゲート下げ
      lines[3]:
        - text: 流れが荷台へ
        - text: 大きい後流
        - text: 抗力増
          tone: tip
      badge: 潜り
      badge_tone: warning
    - id: bands
      title: 帯
      lines[3]:
        - text: 2D 25–45%
        - text: 3D 〜1–8%
        - text: SSIS の参照帯
          tone: tip
      badge: SSIS
    - id: accept
      title: 受入
      lines[3]:
        - text: 離散欠損積分
        - text: ΔCd > 0
        - text: 時間発展なし
          tone: tip
      badge: FFSS
  columns: 4
  caption: テールゲートの効果を静止カードに並べた。
  tags[2]: 後流,抗力
```

### 数値コマ

```toon
frames:
  title: 荷台抗力の離散標本
  numbered: false
  guide: true
  frames[2]:
    - label: ゲート上げ
      checklist:
        sections[1]:
          - heading: ゲート上げ
            items[3]{label,state}:
              Cd  0.280463,info
              D / N  408.915179,info
              ΔCd/Cd  0.0,info
    - label: ゲート下げ
      checklist:
        sections[1]:
          - heading: ゲート下げ
            items[3]{label,state}:
              Cd  0.454736,info
              D / N  663.005566,info
              ΔCd/Cd  0.621377,info
```

### 比較

```toon
compare:
  title: テールゲート上げ vs 下げ
  sides[2]:
    - label: 上げ（閉じた荷台）
      body:
        checklist:
          sections[1]:
            - heading: 上げ（閉じた荷台）
              items[2]{label,state}:
                Cd  0.2805,info
                D / N  408.9152,info
      tone: success
      verdict: 細い後流
    - label: 下げ（開いた荷台）
      body:
        checklist:
          sections[1]:
            - heading: 下げ（開いた荷台）
              items[2]{label,state}:
                Cd  0.4547,info
                D / N  663.0056,info
      tone: warning
      verdict: 太い後流
  caption: 下げたほうが後流欠損が大きく、相対 ΔCd は正。
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.pickup_bed_drag
python -m unittest discover -s tests -p 'test_pickup_bed_drag.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
