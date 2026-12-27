# ばね鉢・円盤ラグランジュの離散受入（静止投影）

L = T − V の 2 自由度を RK4 で積分し、エネルギー保存と小振動モーダルを受け入れる。
閉形式は SciSeqInfSuites、作用の停留は Aoi。周波数は微小振幅の線形解析参照で、非線形軌道から計測した値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| max \|ΔE\| | 1.998401e-15 J |
| 線形解析参照 ω_x | 8.164966 rad/s |
| 線形解析参照 ω_φ | 8.082904 rad/s |
| モーダル \|Δx\| | 3.540446e-05 m |
| モーダル \|Δφ\| | 1.975529e-03 rad |

[計算コード](../fluidlib/lagrangian_disk_bowl_sim.py)

## 静止投影（アニメーションなし）

### レッスン

```toon
frames:
  title: ばね鉢と円盤
  numbered: false
  guide: true
  frames[4]:
    - label: 01 ラグランジアン
      checklist:
        sections[1]:
          - heading: 01 ラグランジアン
            items[2]{label,state}:
              L = T − V（ばねの縦揺れ x とリム角 φ）,info
              "閉形式の T,V,EL は SSIS lagrangian_disk_bowl_reference",info
    - label: 02 オイラー・ラグランジュ
      checklist:
        sections[1]:
          - heading: 02 オイラー・ラグランジュ
            items[2]{label,state}:
              d/dt(∂L/∂q̇) = ∂L/∂q が連成2式を与える,info
              離散は RK4 で積分する,info
    - label: 03 エネルギー
      checklist:
        sections[1]:
          - heading: 03 エネルギー
            items[2]{label,state}:
              E = T + V が軌道上でほぼ一定,info
              作用の停留は Aoi の数学命題,info
    - label: 04 小振動
      checklist:
        sections[1]:
          - heading: 04 小振動
            items[2]{label,state}:
              "線形の解析参照: ω_x = √(k/M)、ω_φ = √(g/R)",info
              微小振幅の参照であり、非線形軌道からの周波数計測ではない,info
```

### つくりかた

```toon
"card-board":
  title: ラグランジュ円盤のつくりかた
  numbered: true
  layout: grid
  cards[4]:
    - id: L
      title: L
      lines[3]:
        - text: ばね + 重力
        - text: リム運動学
        - text: SSIS 閉形式
          tone: tip
      badge: T−V
    - id: el
      title: EL
      lines[3]:
        - text: x と φ が連成
        - text: 質量行列を解く
        - text: RK4 離散
          tone: tip
      badge: 2DOF
    - id: E
      title: エネルギー
      lines[3]:
        - text: T+V ≈ 一定
        - text: 作用は Aoi
        - text: 停留検査は数学側
          tone: tip
      badge: 保存
      badge_tone: success
    - id: mode
      title: 小振動
      lines[3]:
        - text: "縦: √(k/M)"
        - text: "角: √(g/R)"
        - text: 製造解と照合
          tone: tip
      badge: ω
  columns: 4
  caption: 動画の作用原理デモを静止カードに写した。
  tags[2]: 解析力学,EL
```

### 数値コマ

```toon
frames:
  title: 円盤ラグランジュの離散標本
  numbered: false
  guide: true
  frames[2]:
    - label: 開始
      checklist:
        sections[1]:
          - heading: 開始
            items[4]{label,state}:
              E / J  -1.153993,info
              max|ΔE| / J  0.0,info
              |Δx| / m  0.0,info
              |Δφ| / rad  0.0,info
    - label: 終了
      checklist:
        sections[1]:
          - heading: 終了
            items[4]{label,state}:
              E / J  -1.153993,info
              max|ΔE| / J  1.998401e-15,info
              |Δx| / m  3.5e-05,info
              |Δφ| / rad  0.001976,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lagrangian_disk_bowl
python -m unittest discover -s tests -p 'test_lagrangian_disk_bowl.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
