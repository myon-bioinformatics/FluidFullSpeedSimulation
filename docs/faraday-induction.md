# ファラデー誘導の離散受入（静止投影）

短い動画 [Electromagnetic Induction](https://x.com/cosmosarcive/status/2134148468969025800)
から、**静止で検査できる主張だけ**を取る。六枚は磁束、Faraday、Lenz、動く棒、自己誘導、交流発電機。
場のソルバや相互インダクタンスの RK4（`mutual_inductance_sim`）は使わない。
アニメーションエンジンや中割は置かない。

表示値は θ=40° で Φ=0.76 BA、N=8、B=0.5 T、L=0.2 m、例 0.5 T × 0.2 m × 2.20 m/s = 0.22 V、
ωt=72° で ε=0.95 ε_max。面積 A と角速度 ω は動画に印刷されないので模型値として置く。

## 数値受け入れ

閉形式の正本は SSIS `faraday_induction_reference`。磁束または発電機角を固定格子で標本し、
文書化した刻み dt の中心差分 dΦ/dt を解析起電力と比べる。静止磁石では起電力 0。
動く棒は離散 Δx/Δt を BLv と比べる。発電機標本は NBA ω sin(ωt) と比べる。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| θ=40° の Φ/(BA) | 0.766044 |
| \|Φ/(BA) − 0.76\| | 6.044e-03 |
| 静止磁石の ε | `< 1e-12` V |
| 有限差分と閉形式の最大 \|Δε\| | 6.615e-06 V |
| 発電機標本と NBA ω sin(ωt) | `< 1e-12` V |
| 棒の \|Δx/Δt − v\| | `< 1e-12` m/s |
| 棒の \|ε − BLv\| | `< 1e-12` V |
| 例 0.5 T × 0.2 m × 2.20 m/s | 0.22 V |
| ωt=72° の ε/ε_max | 0.951057 |
| \|ε/ε_max − 0.95\| | 1.057e-03 |
| 有限差分の許容 | 5.0e-05 V |
| 有限差分を受け入れ | true |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。表示 0.76 と 0.95 は丸め桁である。

## 計算条件

- 模型: B = 0.5 T、A = 0.04 m²、N = 8、ω = 2π rad/s
- 発電機格子: dt = 0.001 s、1000 歩。有限差分の許容 5e-5 V
- 動く棒: L = 0.2 m、v = 2.20 m/s、dt = 0.05 s、8 歩
- 自己誘導の A = 1e-4 m²、ℓ = 0.10 m は模型。μ₀ は Maxwell 真空の正本
- 観測は既存格子点のみ

### 六枚

- **01 磁束**: Φ = BA cos θ / θ=40° の表示は 0.76 BA。格子上で θ を標本する。
- **02 Faraday**: ε = −N dΦ/dt、N=8 / 有限差分の dΦ/dt を閉形式の起電力と比べる。
- **03 Lenz**: dΦ/dt > 0 なら ε < 0 / 符号はレンツ。静止磁石では ε=0。
- **04 動く棒**: ε = B L v、B=0.5 T、L=0.2 m / 離散 Δx/Δt を BLv と比べる。例は 2.20 m/s で 0.22 V。
- **05 自己誘導**: ε = −L dI/dt、L = μ₀ N² A / ℓ / μ₀ は Maxwell 真空の正本。
- **06 交流発電機**: ε = NBA ω sin(ωt) / ωt=72° の表示は 0.95 ε_max。

[計算コード](../fluidlib/faraday_induction_sim.py)

## 静止投影（アニメーションなし）

六枚は番号付き `card-board` と手送り `guide`、磁束と棒の位置は `spatial`、有限差分と閉形式は `compare`、観測は `state_frames` で残す。GIF 系列や再生ループは書かない。theme: auto は Pages 側。

### 発電機の磁束

```toon
spatial:
  title: 発電機の磁束と角度
  x_title: ωt / rad
  y_title: Φ / Wb
  anchors:
    "始点"[2]: 0,0.02
    "終点"[2]: 6.283185307179586,0.02
  elements[1]:
    - type: polyline
      name: generator flux
      points[41]:
        - [2]: 0,0.02
        - [2]: 0.15707963267948966,0.019753766811902756
        - [2]: 0.3141592653589793,0.019021130325903073
        - [2]: 0.47123889803846897,0.01782013048376736
        - [2]: 0.6283185307179586,0.016180339887498948
        - [2]: 0.7853981633974483,0.014142135623730952
        - [2]: 0.9424777960769379,0.011755705045849463
        - [2]: 1.0995574287564276,0.009079809994790937
        - [2]: 1.2566370614359172,0.006180339887498949
        - [2]: 1.413716694115407,0.0031286893008046187
        - [2]: 1.5707963267948966,1.2246467991473532e-18
        - [2]: 1.7278759594743864,-0.003128689300804621
        - [2]: 1.8849555921538759,-0.006180339887498947
        - [2]: 2.0420352248333655,-0.009079809994790935
        - [2]: 2.199114857512855,-0.011755705045849461
        - [2]: 2.356194490192345,-0.014142135623730949
        - [2]: 2.5132741228718345,-0.016180339887498948
        - [2]: 2.670353755551324,-0.017820130483767356
        - [2]: 2.827433388230814,-0.019021130325903073
        - [2]: 2.9845130209103035,-0.019753766811902752
        - [2]: 3.141592653589793,-0.02
        - [2]: 3.2986722862692828,-0.019753766811902756
        - [2]: 3.455751918948773,-0.019021130325903073
        - [2]: 3.6128315516282625,-0.017820130483767353
        - [2]: 3.7699111843077517,-0.01618033988749895
        - [2]: 3.9269908169872414,-0.014142135623730954
        - [2]: 4.084070449666731,-0.011755705045849465
        - [2]: 4.241150082346221,-0.009079809994790938
        - [2]: 4.39822971502571,-0.006180339887498951
        - [2]: 4.5553093477052,-0.003128689300804621
        - [2]: 4.71238898038469,-3.673940397442059e-18
        - [2]: 4.869468613064179,0.0031286893008046135
        - [2]: 5.026548245743669,0.006180339887498945
        - [2]: 5.183627878423159,0.009079809994790933
        - [2]: 5.340707511102648,0.011755705045849458
        - [2]: 5.497787143782138,0.014142135623730947
        - [2]: 5.654866776461628,0.016180339887498948
        - [2]: 5.811946409141117,0.017820130483767356
        - [2]: 5.969026041820607,0.019021130325903073
        - [2]: 6.126105674500097,0.019753766811902752
        - [2]: 6.283185307179586,0.02
```

### 動く棒の位置

```toon
spatial:
  title: 動く棒の位置
  x_title: t / s
  y_title: x / m
  anchors:
    "始点"[2]: 0,0
    "終点"[2]: 0.4,0.88
  elements[1]:
    - type: polyline
      name: bar x
      points[9]:
        - [2]: 0,0
        - [2]: 0.05,0.11000000000000001
        - [2]: 0.1,0.22000000000000003
        - [2]: 0.15000000000000002,0.33000000000000007
        - [2]: 0.2,0.44000000000000006
        - [2]: 0.25,0.55
        - [2]: 0.30000000000000004,0.66
        - [2]: 0.35000000000000003,0.77
        - [2]: 0.4,0.88
```

### 六枚のカード

```toon
"card-board":
  title: 電磁誘導の六枚
  numbered: true
  layout: grid
  cards[6]:
    - id: flux
      title: 磁束
      lines[3]:
        - text: BA cos θ
        - text: θ=40°
        - text: 表示 0.76 BA
          tone: tip
      badge: Φ
    - id: faraday
      title: Faraday
      lines[3]:
        - text: ε=−N dΦ/dt
        - text: 有限差分
        - text: 閉形式は SSIS
          tone: tip
      badge: N=8
    - id: lenz
      title: Lenz
      lines[3]:
        - text: 磁束の変化に逆らう
        - text: 静止なら 0
        - text: dΦ/dt の符号
          tone: tip
      badge: 符号
    - id: bar
      title: 動く棒
      lines[3]:
        - text: 0.5 T × 0.2 m
        - text: Δx/Δt
        - text: 例 0.22 V
          tone: tip
      badge: BLv
    - id: self
      title: 自己誘導
      lines[3]:
        - text: −L dI/dt
        - text: μ₀ N² A/ℓ
        - text: 模型の A と ℓ
          tone: tip
      badge: L
    - id: ac
      title: 交流発電機
      lines[3]:
        - text: NBA ω sin(ωt)
        - text: ωt=72°
        - text: 表示 0.95 ε_max
          tone: tip
      badge: sin
  columns: 3
  caption: "六枚を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。"
  tags[3]: ファラデー,誘導,静止投影
  legend[3]{key,label,tone,mark}:
    flux,磁束,info,Φ
    emf,起電力,success,ε
    lenz,レンツ,warning,−
  groups[2]:
    - label: 法則
      ids[3]: flux,faraday,lenz
    - label: 装置
      ids[3]: bar,self,ac
```

### 手送りレッスン

```toon
frames:
  title: ファラデー誘導（静止）
  numbered: false
  guide: true
  frames[6]:
    - label: 01 磁束
      checklist:
        sections[1]:
          - heading: 01 磁束
            items[2]{label,state}:
              Φ = BA cos θ,info
              θ=40° の表示は 0.76 BA。格子上で θ を標本する。,info
    - label: 02 Faraday
      checklist:
        sections[1]:
          - heading: 02 Faraday
            items[2]{label,state}:
              ε = −N dΦ/dt、N=8,info
              有限差分の dΦ/dt を閉形式の起電力と比べる。,info
    - label: 03 Lenz
      checklist:
        sections[1]:
          - heading: 03 Lenz
            items[2]{label,state}:
              dΦ/dt > 0 なら ε < 0,info
              符号はレンツ。静止磁石では ε=0。,info
    - label: 04 動く棒
      checklist:
        sections[1]:
          - heading: 04 動く棒
            items[2]{label,state}:
              ε = B L v、B=0.5 T、L=0.2 m,info
              離散 Δx/Δt を BLv と比べる。例は 2.20 m/s で 0.22 V。,info
    - label: 05 自己誘導
      checklist:
        sections[1]:
          - heading: 05 自己誘導
            items[2]{label,state}:
              ε = −L dI/dt、L = μ₀ N² A / ℓ,info
              μ₀ は Maxwell 真空の正本。,info
    - label: 06 交流発電機
      checklist:
        sections[1]:
          - heading: 06 交流発電機
            items[2]{label,state}:
              ε = NBA ω sin(ωt),info
              ωt=72° の表示は 0.95 ε_max。,info
```

### 観測コマ

```toon
frames:
  title: ファラデー誘導の観測
  numbered: false
  guide: true
  frames[3]:
    - label: 静止磁石
      checklist:
        sections[1]:
          - heading: 静止磁石
            items[4]{label,state}:
              emf_v  -0.0,info
              lenz  0.0,info
              N  8.0,info
              Φ_Wb  0.02,info
    - label: 動く棒
      checklist:
        sections[1]:
          - heading: 動く棒
            items[4]{label,state}:
              emf_v  0.22,info
              lenz  0.0,info
              N  8.0,info
              Φ_Wb  0.02,info
    - label: 発電機 72°
      checklist:
        sections[1]:
          - heading: 発電機 72°
            items[4]{label,state}:
              emf_v  0.956106292717,info
              lenz  -1.0,info
              N  8.0,info
              Φ_Wb  0.015320888862,info
```

### 有限差分と閉形式

```toon
compare:
  title: 有限差分の起電力と閉形式
  sides[2]:
    - label: 有限差分
      body:
        checklist:
          sections[1]:
            - heading: 有限差分
              items[2]{label,state}:
                emf_v  1.005303034489,info
                dt_s  0.001,info
      tone: info
      verdict: 格子上の ΔΦ/Δt
    - label: 閉形式
      body:
        checklist:
          sections[1]:
            - heading: 閉形式
              items[2]{label,state}:
                emf_v  1.005309649149,info
                誤差_v  6.614659e-06,info
      tone: success
      verdict: NBA ω sin(ωt)
  caption: 刻み dt=0.001 s。中心差分の −N ΔΦ/Δt と SSIS の NBA ω sin(ωt) を比べる。
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.faraday_induction
python -m unittest discover -s tests -p 'test_faraday_induction.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
