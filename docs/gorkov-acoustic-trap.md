# 音響トラクタービームの離散受入（静止投影）

定在超音波の Gor'kov ポテンシャルを軸上で標本し、圧力ノード罠が極小で復元力を持つことを受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 波長 λ | 8.575000e-03 m |
| 罠 z/λ | 0.250000 |
| 罠での \|F\| | 1.289607e-22 N |
| 復元積 | -4.491267e-11 N·m |
| 曲率（U の 2 階差分） | 2.761435e-11 J |

[計算コード](../fluidlib/gorkov_acoustic_trap_sim.py)

## 静止投影（アニメーションなし）

### レッスン

```toon
frames:
  title: 音響トラクタービーム
  numbered: false
  guide: true
  frames[4]:
    - label: 01 定在波
      checklist:
        sections[1]:
          - heading: 01 定在波
            items[2]{label,state}:
              p ∝ cos(kz)、v ∝ sin(kz)（40 kHz）,info
              閉形式の振幅は SSIS gorkov_acoustic_trap_reference,info
    - label: 02 Gor'kov ポテンシャル
      checklist:
        sections[1]:
          - heading: 02 Gor'kov ポテンシャル
            items[2]{label,state}:
              "U = 2π R³ [(f₁/3) κ₀⟨|p|²⟩ − (f₂/2) ρ₀⟨|v|²⟩]",info
              微小粒子の時間平均力は −∇U,info
    - label: 03 ツインローブの罠
      checklist:
        sections[1]:
          - heading: 03 ツインローブの罠
            items[2]{label,state}:
              圧力ノード付近が U の極小（Marzo 流トラクター）,info
              離散格子で曲率と復元力を受け入れる,info
    - label: 04 役割分担
      checklist:
        sections[1]:
          - heading: 04 役割分担
            items[2]{label,state}:
              数学 → Aoi / 閉形式 → SSIS / 離散受入 → FFSS,info
              フェーズドアレイの動画再生は置かない,info
```

### つくりかた

```toon
"card-board":
  title: Gor'kov 罠のつくりかた
  numbered: true
  layout: grid
  cards[4]:
    - id: wave
      title: 定在波
      lines[3]:
        - text: p∝cos(kz)
        - text: λ = c/f
        - text: SSIS 波長
          tone: tip
      badge: 40 kHz
    - id: gorkov
      title: Gor'kov
      lines[3]:
        - text: 圧力・速度の2次平均
        - text: F = −∇U
        - text: 微小球近似
          tone: tip
      badge: U
    - id: trap
      title: 罠
      lines[3]:
        - text: ノードで U 極小
        - text: オフセットで復元
        - text: 触らずに動かす
          tone: tip
      badge: min
      badge_tone: success
    - id: accept
      title: 受入
      lines[3]:
        - text: 格子曲率 > 0
        - text: 復元積 < 0
        - text: 時間発展ソルバなし
          tone: tip
      badge: FFSS
  columns: 4
  caption: 超音波トラクターの段階を静止カードに並べた。
  tags[2]: 音響,Gor'kov
```

### 数値コマ

```toon
frames:
  title: Gor'kov 離散標本
  numbered: false
  guide: true
  frames[2]:
    - label: 罠中心
      checklist:
        sections[1]:
          - heading: 罠中心
            items[4]{label,state}:
              z/λ  0.25,info
              |F| / N  0.0,info
              曲率 / J  0.0,info
              復元積 / N·m  -0.0,info
    - label: 参照帯
      checklist:
        sections[1]:
          - heading: 参照帯
            items[4]{label,state}:
              z/λ  0.25,info
              |F| / N  0.0,info
              曲率 / J  0.0,info
              復元積 / N·m  -0.0,info
```

### 比較

```toon
compare:
  title: ノード罠の受入指標
  sides[2]:
    - label: 罠（ノード）
      body:
        checklist:
          sections[1]:
            - heading: 罠（ノード）
              items[2]{label,state}:
                U / J  -0.0,info
                |F| / N  0.0,info
      tone: success
      verdict: U 極小
    - label: 復元検査
      body:
        checklist:
          sections[1]:
            - heading: 復元検査
              items[2]{label,state}:
                復元積 / N·m  -0.0,info
                曲率 / J  0.0,info
      tone: info
      verdict: F が中心向き
  caption: 復元積が負・曲率が正ならトラクター受入。
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gorkov_acoustic_trap
python -m unittest discover -s tests -p 'test_gorkov_acoustic_trap.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
