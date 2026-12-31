# 剛体 6DOF（並進 | 回転 | 合成・静止投影）

空間を動く剛体は独立な動き方がちょうど 6 つある。本体軸の並進
（surge / sway / heave）と、同じ軸まわりの回転（roll / pitch / yaw）。
三パネルは Translation、Rotation、Translation+Rotation を同期した静止図で並べる。

数学命題（DOF・SO(3)/SE(3)）の正本は Aoi。Euler 方程式・運動エネルギー・角速度写像の
閉形式は SciSeqInfSuites。FFSS は離散標本の受入と静止投影、および 3D 用 Plotly 図形 JSON。

着想: [@mathemetica 6DOF](https://x.com/mathemetica/status/2133888977421910273)。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| max \|RᵀR−I\|, \|det R − 1\| | `< 1e-12` |
| mode mask 誤差 | `< 1e-12` |
| 離散合成残差 | `< 1e-12` |
| 標本数 | 5 |
| DOF | 6 |
<!-- /errors -->

差は浮動小数の丸めであり、連続極限の証明ではない。再生ループや自作 WebGL は置かない。

## 計算条件

- 6 パラメータ: surge, sway, heave, roll, pitch, yaw（本体フレーム）
- 姿勢: R = Rz(yaw) Ry(pitch) Rx(roll)、離散左合成でも SO(3) 残差を受入
- モード: translation（R=I）/ rotation（p=0）/ combined
- 観測は既存の手送り格子点のみ（既定 5 点）

### 導出の段階

- **01 並進 3DOF**: surge / sway / heave — 本体軸の直線矢印 / 位置 3 数。向きは固定（R = I）。
- **02 回転 3DOF**: roll / pitch / yaw — 本体軸まわりの弧 / 姿勢 3 角。位置は原点固定。
- **03 合成 6DOF**: Translation + Rotation = 6 独立パラメータ / 離散合成でも RᵀR ≈ I・det R ≈ 1 を受入。
- **04 3D 静止図**: 飛行機シルエットの三パネル / 描画は DRAgoWing の spatial_figure（自作 3D エンジンは置かない）。

[計算コード](../fluidlib/rigid_body_6dof_sim.py)

## 3D 三パネル（DRAgoWing spatial）

自作の 3D タイムラインエンジンは置かない。図形は [DRAgoWing の `spatial_figure`](https://github.com/myon-bioinformatics/DRAgoWing#3d-空間図で複数の軌跡を同時に追う)
の引数（`dims=3`、名前・色・太さ付き polyline）として出し、描画は DRAgoWing に任せる。

```sh
# DRAgoWing 側で figure_fence_spec(記録) → Plotly ホストへ
python -m scripts.rigid_body_6dof --spatial-json
```

生成物: [rigid-body-6dof-spatial.json](rigid-body-6dof-spatial.json)

## 静止投影（アニメーションなし）

並進・回転・合成は独立の `spatial` / `card-board`。段階は手送り `guide`、同一時刻の三モードは `tabs`。3D 飛行機シルエットは DRAgoWing `spatial`（dims=3）の図形記録のみ。theme: auto は Pages 側。

### 独立描写（Translation / Rotation / Combined）

```toon
spatial:
  title: Translation（surge / sway）
  x_title: surge (本体 x) / m
  y_title: sway (本体 y) / m
  anchors:
    origin[2]: -1.3471114790620887e-16,0.2576870748950764
    heave: 0.34490740549596105
  elements[3]:
    - type: polyline
      name: 機体
      points[2]:
        - [2]: -1.2000000000000002,0.2576870748950764
        - [2]: 1.5999999999999999,0.2576870748950764
    - type: polyline
      name: surge
      points[2]:
        - [2]: -1.3500000000000003,0.2576870748950764
        - [2]: 1.3499999999999999,0.2576870748950764
    - type: polyline
      name: sway
      points[2]:
        - [2]: -1.3471114790620887e-16,-1.0923129251049237
        - [2]: -1.3471114790620887e-16,1.6076870748950765
```
```toon
spatial:
  title: Rotation（yaw 平面弧）
  x_title: surge (本体 x) / m
  y_title: sway (本体 y) / m
  anchors:
    origin[2]: 0,0
    heave: 0
  elements[2]:
    - type: polyline
      name: 機体
      points[2]:
        - [2]: -1.0166207516933277,-0.5204438554171551
        - [2]: 1.3554943355911038,0.6939251405562068
    - type: polyline
      name: yaw
      points[25]:
        - [2]: 0.7697837840604568,0.37173574511664137
        - [2]: 0.7451461044295593,0.42102545383724294
        - [2]: 0.7175303211142644,0.46852549027837836
        - [2]: 0.6870546891383803,0.5140324519916685
        - [2]: 0.6538497098367321,0.5573514711807009
        - [2]: 0.6180575720284102,0.5982970491548517
        - [2]: 0.579831543142419,0.6366938506631559
        - [2]: 0.5393353129030151,0.6723774547067707
        - [2]: 0.49674229238517786,0.7051950586149348
        - [2]: 0.45223487144176433,0.7350061323694633
        - [2]: 0.4060036376821574,0.7616830203758599
        - [2]: 0.3582465603468643,0.7851114881041709
        - [2]: 0.30916814257283465,0.80519121125878
        - [2]: 0.2589785456796322,0.8218362053824438
        - [2]: 0.20789268922640072,0.8349751940549389
        - [2]: 0.15612933069331678,0.8445519141096355
        - [2]: 0.10391012872847424,0.8505253565610144
        - [2]: 0.051458693971524055,0.8528699422114392
        - [2]: -0.0010003684814134106,0.8515756311852074
        - [2]: -0.05324242087125308,0.84664796592084
        - [2]: -0.10504375470931604,0.8381080474375076
        - [2]: -0.15618254873142184,0.8259924449772278
        - [2]: -0.20643981877059756,0.8103530394097571
        - [2]: -0.2556003554808991,0.7912568010707404
        - [2]: -0.30345364589686985,0.7687855029844531
```
```toon
spatial:
  title: Translation + Rotation
  x_title: surge (本体 x) / m
  y_title: sway (本体 y) / m
  anchors:
    origin[2]: -1.3471114790620887e-16,0.2576870748950764
    heave: 0.34490740549596105
  elements[4]:
    - type: polyline
      name: 機体
      points[2]:
        - [2]: -1.0166207516933279,-0.2627567805220787
        - [2]: 1.3554943355911035,0.9516122154512832
    - type: polyline
      name: surge
      points[2]:
        - [2]: -1.143698345654994,-0.32781226244922307
        - [2]: 1.1436983456549936,0.843186412239376
    - type: polyline
      name: sway
      points[2]:
        - [2]: 0.5608552195713485,-0.9584207014157478
        - [2]: -0.5608552195713488,1.4737948512059005
    - type: polyline
      name: yaw
      points[25]:
        - [2]: 0.7697837840604567,0.6294228200117178
        - [2]: 0.7451461044295592,0.6787125287323194
        - [2]: 0.7175303211142643,0.7262125651734548
        - [2]: 0.6870546891383802,0.7717195268867449
        - [2]: 0.653849709836732,0.8150385460757774
        - [2]: 0.61805757202841,0.8559841240499282
        - [2]: 0.5798315431424189,0.8943809255582322
        - [2]: 0.539335312903015,0.930064529601847
        - [2]: 0.49674229238517775,0.9628821335100113
        - [2]: 0.4522348714417642,0.9926932072645398
        - [2]: 0.4060036376821573,1.0193700952709364
        - [2]: 0.3582465603468642,1.0427985629992473
        - [2]: 0.30916814257283454,1.0628782861538564
        - [2]: 0.2589785456796321,1.0795232802775203
        - [2]: 0.20789268922640058,1.0926622689500154
        - [2]: 0.15612933069331664,1.102238989004712
        - [2]: 0.1039101287284741,1.1082124314560908
        - [2]: 0.051458693971523924,1.1105570171065156
        - [2]: -0.0010003684814135453,1.1092627060802838
        - [2]: -0.053242420871253214,1.1043350408159165
        - [2]: -0.10504375470931618,1.095795122332584
        - [2]: -0.15618254873142198,1.0836795198723042
        - [2]: -0.2064398187705977,1.0680401143048335
        - [2]: -0.2556003554808992,1.0489438759658167
        - [2]: -0.30345364589686996,1.0264725778795296
```

### つくりかた

```toon
"card-board":
  title: 6DOF 静止投影のつくりかた
  numbered: true
  layout: grid
  cards[3]:
    - id: translation
      title: Translation
      lines[3]:
        - text: surge / sway / heave
        - text: 本体軸の両矢印
        - text: R は単位行列のまま
          tone: tip
      badge: 3DOF
    - id: rotation
      title: Rotation
      lines[3]:
        - text: roll / pitch / yaw
        - text: 本体軸まわりの弧
        - text: 位置は原点固定
          tone: tip
      badge: 3DOF
    - id: combined
      title: Translation + Rotation
      lines[3]:
        - text: 位置 3 + 姿勢 3
        - text: 同期した静止三パネル
        - text: 中割り・再生ループなし
          tone: tip
      badge: 6DOF
      badge_tone: success
  columns: 3
  caption: "三パネルは独立描写。3D は DRAgoWing に渡す図形記録だけを持つ。theme: auto は Pages / guide.page.toon 側。"
  tags[3]: 剛体,6DOF,SE(3)
```

### 手送りレッスン

```toon
frames:
  title: 剛体 6DOF（並進 | 回転 | 合成）
  numbered: false
  guide: true
  frames[4]:
    - label: 01 並進 3DOF
      checklist:
        sections[1]:
          - heading: 01 並進 3DOF
            items[2]{label,state}:
              surge / sway / heave — 本体軸の直線矢印,info
              位置 3 数。向きは固定（R = I）。,info
    - label: 02 回転 3DOF
      checklist:
        sections[1]:
          - heading: 02 回転 3DOF
            items[2]{label,state}:
              roll / pitch / yaw — 本体軸まわりの弧,info
              姿勢 3 角。位置は原点固定。,info
    - label: 03 合成 6DOF
      checklist:
        sections[1]:
          - heading: 03 合成 6DOF
            items[2]{label,state}:
              Translation + Rotation = 6 独立パラメータ,info
              離散合成でも RᵀR ≈ I・det R ≈ 1 を受入。,info
    - label: 04 3D 静止図
      checklist:
        sections[1]:
          - heading: 04 3D 静止図
            items[2]{label,state}:
              飛行機シルエットの三パネル,info
              描画は DRAgoWing の spatial_figure（自作 3D エンジンは置かない）。,info
```

### 三パネルの layout compare

```toon
"card-board":
  title: Translation | Rotation | Combined（格子）
  numbered: true
  layout: grid
  cards[3]:
    - id: translation
      title: Translation
      lines[3]:
        - text: surge / sway / heave
        - text: 本体軸の両矢印
        - text: R は単位行列のまま
          tone: tip
      badge: 3DOF
    - id: rotation
      title: Rotation
      lines[3]:
        - text: roll / pitch / yaw
        - text: 本体軸まわりの弧
        - text: 位置は原点固定
          tone: tip
      badge: 3DOF
    - id: combined
      title: Translation + Rotation
      lines[3]:
        - text: 位置 3 + 姿勢 3
        - text: 同期した静止三パネル
        - text: 中割り・再生ループなし
          tone: tip
      badge: 6DOF
      badge_tone: success
  columns: 3
  caption: samples=5 ortho≤<1e-12（空間図は別 TOON / DRAgoWing）
  tags[2]: 剛体,6DOF
```
```toon
"card-board":
  title: Translation | Rotation | Combined（縦並び）
  numbered: true
  layout: rows
  cards[3]:
    - id: translation
      title: Translation
      lines[3]:
        - text: surge / sway / heave
        - text: 本体軸の両矢印
        - text: R は単位行列のまま
          tone: tip
      badge: 3DOF
    - id: rotation
      title: Rotation
      lines[3]:
        - text: roll / pitch / yaw
        - text: 本体軸まわりの弧
        - text: 位置は原点固定
          tone: tip
      badge: 3DOF
    - id: combined
      title: Translation + Rotation
      lines[3]:
        - text: 位置 3 + 姿勢 3
        - text: 同期した静止三パネル
        - text: 中割り・再生ループなし
          tone: tip
      badge: 6DOF
      badge_tone: success
  caption: samples=5 ortho≤<1e-12（空間図は別 TOON / DRAgoWing）
  tags[2]: 剛体,6DOF
```

### 6DOF 標本

```toon
frames:
  title: 6DOF 標本（手送り・合成モード）
  numbered: false
  guide: true
  frames[5]:
    - label: t=0.00
      checklist:
        sections[1]:
          - heading: t=0.00
            items[7]{label,state}:
              surge / m  0.0,info
              sway / m  0.257687,info
              heave / m  0.344907,info
              roll / rad  0.132984,info
              pitch / rad  0.311923,info
              yaw / rad  0.47315,info
              R_ortho  0.0,info
    - label: t=0.25
      checklist:
        sections[1]:
          - heading: t=0.25
            items[7]{label,state}:
              surge / m  0.55,info
              sway / m  0.305937,info
              heave / m  0.059489,info
              roll / rad  0.429901,info
              pitch / rad  0.158759,info
              yaw / rad  -0.161645,info
              R_ortho  0.0,info
    - label: t=0.50
      checklist:
        sections[1]:
          - heading: t=0.50
            items[7]{label,state}:
              surge / m  0.0,info
              sway / m  -0.257687,info
              heave / m  -0.344907,info
              roll / rad  -0.132984,info
              pitch / rad  -0.311923,info
              yaw / rad  -0.47315,info
              R_ortho  0.0,info
    - label: t=0.75
      checklist:
        sections[1]:
          - heading: t=0.75
            items[7]{label,state}:
              surge / m  -0.55,info
              sway / m  -0.305937,info
              heave / m  -0.059489,info
              roll / rad  -0.429901,info
              pitch / rad  -0.158759,info
              yaw / rad  0.161645,info
              R_ortho  0.0,info
    - label: t=1.00
      checklist:
        sections[1]:
          - heading: t=1.00
            items[7]{label,state}:
              surge / m  -0.0,info
              sway / m  0.257687,info
              heave / m  0.344907,info
              roll / rad  0.132984,info
              pitch / rad  0.311923,info
              yaw / rad  0.47315,info
              R_ortho  0.0,info
```

### 同一時刻の三モード

```toon
frames:
  title: 同一時刻の三モード（step=4）
  numbered: false
  tabs: true
  frames[3]:
    - label: translation
      checklist:
        sections[1]:
          - heading: translation
            items[7]{label,state}:
              surge / m  -0.0,info
              sway / m  0.257687,info
              heave / m  0.344907,info
              roll / rad  0.0,info
              pitch / rad  0.0,info
              yaw / rad  0.0,info
              active_dof  3.0,info
    - label: rotation
      checklist:
        sections[1]:
          - heading: rotation
            items[7]{label,state}:
              surge / m  0.0,info
              sway / m  0.0,info
              heave / m  0.0,info
              roll / rad  0.132984,info
              pitch / rad  0.311923,info
              yaw / rad  0.47315,info
              active_dof  3.0,info
    - label: combined
      checklist:
        sections[1]:
          - heading: combined
            items[7]{label,state}:
              surge / m  -0.0,info
              sway / m  0.257687,info
              heave / m  0.344907,info
              roll / rad  0.132984,info
              pitch / rad  0.311923,info
              yaw / rad  0.47315,info
              active_dof  6.0,info
```

### 残差 bento

```toon
bento:
  title: 6DOF 離散受入
  cards[4]:
    - id: ortho
      label: "|RᵀR−I|, |det−1|"
      body:
        checklist:
          sections[1]:
            - heading: "|RᵀR−I|, |det−1|"
              items[1]{label,state}:
                6DOF  8.881784197001252e-16,info
      tone: accent
    - id: mask
      label: mode mask 誤差
      body:
        checklist:
          sections[1]:
            - heading: mode mask 誤差
              items[1]{label,state}:
                6DOF  2.220446049250313e-16,info
    - id: compose
      label: 合成残差
      body:
        checklist:
          sections[1]:
            - heading: 合成残差
              items[1]{label,state}:
                6DOF  8.881784197001252e-16,info
    - id: dof
      label: DOF
      body:
        checklist:
          sections[1]:
            - heading: DOF
              items[1]{label,state}:
                6DOF  6.0,info
  columns: 2
```

### 3D 三パネル（DRAgoWing spatial）

図形記録は `docs/rigid-body-6dof-spatial.json`（`dragowing-figure` の `{kind, args}`）。描画は DRAgoWing の `spatial_figure(dims=3)` と Plotly ホストが担う。

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rigid_body_6dof
python -m unittest discover -s tests -p 'test_rigid_body_6dof.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
