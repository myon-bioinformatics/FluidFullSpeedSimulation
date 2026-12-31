# テニスラケット中間軸の離散受入（静止投影）

短い動画 [tennis racket / intermediate axis](https://x.com/matharium/status/2134322616655626269)
から、**静止で検査できる主張だけ**を取る。I1=0.42、I2=0.75、I3=1.15。軸2 が中間で不安定、
軸1 と軸3 は安定。自転は 2 turns/s。印刷 λ は 6.5 s⁻¹、反転間隔は 1.7 s。
キャプションの 1% nudge は動画に印刷されないので、使うときは模型値と書く。
アニメーションエンジンや中割は置かない。`rigid_body_6dof_sim` は姿勢の受入であり、ここへ折り込まない。

動画の軸は SSIS の (p, q, r) に写す。軸1（横棒）は ω1=p・I1=Ix、軸2（中間）は ω2=q・I2=Iy、
軸3（柄）は ω3=r・I3=Iz。

## 数値受け入れ

閉形式の正本は SSIS `tennis_racket_reference`（Euler RHS は `rigid_body_6dof_reference`）。
トルクなし Euler 方程式を `rk4_step` で積分し、|L| と回転エネルギーの保存を文書化した許容で見る。
軸2 まわりでは模型の小さな nudge で ω2 が反転し、軸2 の傾きが約 180° まで行く。
測定した反転間隔は印刷 1.7 s との照合として残し、模型を 1.7 s に合わせない。
軸1 と軸3 の自転は初期軸の近くに留まる。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 軸写像 ω2=q, I2=Iy | 12.5664 rad/s / 0.75 kg·m² |
| λ | 6.56936 s⁻¹ |
| \|λ − 印刷 6.5 s⁻¹\| | 6.936e-02 s⁻¹ |
| 最大 \|Δ\|L\|\| | 5.334e-11 kg·m²/s |
| 最大 \|ΔT\| | 6.702e-10 J |
| 保存を受け入れ | true |
| 軸2 の ω2 が反転 | true |
| 軸2 の最大傾き | 179.679° |
| 軸1 の最大傾き | 1.02303° |
| 軸3 の最大傾き | 0.373663° |
| 測定した平均反転間隔 | 1.82067 s |
| \|測定間隔 − 印刷 1.7 s\| | 1.207e-01 s |
| 模型 nudge 比 | 0.01 |
| nudge は動画印刷か | false |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。印刷 6.5 s⁻¹ と 1.7 s は画面の桁である。

## 計算条件

- 模型: I = (0.42, 0.75, 1.15) kg·m²、Ω = 4π rad/s（2 turns/s）
- 格子: dt = 0.001 s、8000 歩
- nudge 比 0.01 は模型値。動画の測定ではない
- |L| の許容 1e-8 kg·m²/s、回転エネルギーの許容 1e-8 J
- 安定軸の傾き許容 5°。傾きは保存された L 方向との角
- 観測は既存格子点のみ

### 五枚

- **01 軸写像**: 動画の軸1/2/3 は SSIS の (p,q,r) と (Ix,Iy,Iz) / 軸1 は横棒で安定、軸2 は中間で不安定、軸3 は柄で安定。
- **02 保存**: トルクなしでは |L| と回転エネルギーが残る / 文書化した許容で離散軌道を受け入れる。
- **03 中間軸**: 軸2 まわりの自転は模型の小さな nudge で ω2 が反転する / 1% nudge は動画に印刷されない模型値。
- **04 安定軸**: 軸1 と軸3 の自転は初期軸の近くに留まる / 傾きは保存された L 方向との角。
- **05 反転間隔**: 測定した反転間隔を印刷 1.7 s と比べる / 模型を 1.7 s に合わせていない。λ の印刷 6.5 s⁻¹ も照合だけ。

[計算コード](../fluidlib/tennis_racket_sim.py)

## 静止投影（アニメーションなし）

五枚は番号付き `card-board` と手送り `guide`、ω と傾きは `spatial` と `state_frames`、安定軸と中間軸は `compare`、同一時刻の軸は `tabs`、残差は `bento` で残す。GIF 系列や再生ループは書かない。theme: auto は Pages 側。

### 中間軸の ω

```toon
spatial:
  title: 中間軸の自転角速度
  x_title: t / s
  y_title: ω2 / rad s⁻¹
  anchors:
    "始点"[2]: 0,12.566370614359172
    "終点"[2]: 8,10.726811137615787
  elements[1]:
    - type: polyline
      name: omega2
      points[41]:
        - [2]: 0,12.566370614359172
        - [2]: 0.2,12.564457968013464
        - [2]: 0.4,12.535964045088972
        - [2]: 0.6,12.14790245620837
        - [2]: 0.8,7.791190545160519
        - [2]: 1,-6.649282046108758
        - [2]: 1.2,-12.0197752182289
        - [2]: 1.4000000000000001,-12.526369777921943
        - [2]: 1.6,-12.563765840497659
        - [2]: 1.8,-12.566358653361391
        - [2]: 2,-12.564983705352274
        - [2]: 2.2,-12.543277371132248
        - [2]: 2.4,-12.246404076336566
        - [2]: 2.6,-8.756434062426234
        - [2]: 2.8000000000000003,5.331366709600063
        - [2]: 3,11.853578916104594
        - [2]: 3.2,12.513785896877309
        - [2]: 3.4,12.562855784414316
        - [2]: 3.6,12.566321879221636
        - [2]: 3.8000000000000003,12.56538220671685
        - [2]: 4,12.548851072821227
        - [2]: 4.2,12.321966945470942
        - [2]: 4.4,9.555436905428353
        - [2]: 4.6000000000000005,-3.8530286597893353
        - [2]: 4.8,-11.638785102820414
        - [2]: 5,-12.497285438204838
        - [2]: 5.2,-12.561660046880519
        - [2]: 5.4,-12.566257552106913
        - [2]: 5.6000000000000005,-12.565683153784127
        - [2]: 5.8,-12.553098356935834
        - [2]: 6,-12.379837098053937
        - [2]: 6.2,-10.205444367637346
        - [2]: 6.4,2.246797380749701
        - [2]: 6.6000000000000005,11.362484436458736
        - [2]: 6.8,12.475657285147442
        - [2]: 7,12.560089629220894
        - [2]: 7.2,12.566160879427144
        - [2]: 7.4,12.565908963988434
        - [2]: 7.6000000000000005,12.556334475770822
        - [2]: 7.8,12.424101042437753
        - [2]: 8,10.726811137615787
```

### 中間軸の傾き

```toon
spatial:
  title: 中間軸の傾き
  x_title: t / s
  y_title: tilt2 / deg
  anchors:
    "始点"[2]: 0,0.32085301131816335
    "終点"[2]: 8,31.394685100097096
  elements[1]:
    - type: polyline
      name: tilt2
      points[41]:
        - [2]: 0,0.32085301131816335
        - [2]: 0.2,1.0498910356225315
        - [2]: 0.4,3.9994823828149615
        - [2]: 0.6,14.831186474054867
        - [2]: 0.8,51.68433854686458
        - [2]: 1,121.94633718989073
        - [2]: 1.2,163.0360104124352
        - [2]: 1.4000000000000001,175.4159781429812
        - [2]: 1.6,178.7900792126385
        - [2]: 1.8,179.6695519620955
        - [2]: 2,179.09028712890543
        - [2]: 2.2,176.51113819274465
        - [2]: 2.4,167.0389062862124
        - [2]: 2.6,134.17114411448605
        - [2]: 2.8000000000000003,64.89679798715116
        - [2]: 3,19.393031641994774
        - [2]: 3.2,5.25319279249146
        - [2]: 3.4,1.3926318068160575
        - [2]: 3.6,0.3583424132208159
        - [2]: 3.8000000000000003,0.786998200771222
        - [2]: 4,3.0427781047906857
        - [2]: 4.2,11.32309408374175
        - [2]: 4.4,40.50179792610996
        - [2]: 4.6000000000000005,107.8550197698612
        - [2]: 4.8,157.84553380455483
        - [2]: 5,173.98078428202797
        - [2]: 5.2,178.39867936592168
        - [2]: 5.4,179.59748502254308
        - [2]: 5.6000000000000005,179.32020073386192
        - [2]: 5.8,177.3469798436451
        - [2]: 6,170.11045672381422
        - [2]: 6.2,144.30267056211488
        - [2]: 6.4,79.70061518317343
        - [2]: 6.6000000000000005,25.2864482173043
        - [2]: 6.8,6.8960145316025105
        - [2]: 7,1.8397941688167778
        - [2]: 7.2,0.4610065451821813
        - [2]: 7.4,0.5866398568087338
        - [2]: 7.6000000000000005,2.3124056753813997
        - [2]: 7.8,8.635689005884284
        - [2]: 8,31.394685100097096
```

### 五枚のカード

```toon
"card-board":
  title: テニスラケットの五枚
  numbered: true
  layout: grid
  cards[5]:
    - id: map
      title: 軸写像
      lines[3]:
        - text: "ω1=p, I1=Ix"
        - text: "ω2=q, I2=Iy"
        - text: "ω3=r, I3=Iz"
          tone: tip
      badge: pqr
    - id: conserve
      title: 保存
      lines[3]:
        - text: |L| と回転 KE
        - text: RK4 格子
        - text: 許容は文書化
          tone: tip
      badge: |L|
    - id: mid
      title: 中間軸
      lines[3]:
        - text: 軸2 が反転
        - text: 傾き 0°→180°
        - text: nudge は模型
          tone: tip
      badge: 不安定
    - id: stable
      title: 安定軸
      lines[3]:
        - text: 初期軸の近く
        - text: λ 成長なし
        - text: 最小と最大
          tone: tip
      badge: 1 と 3
    - id: claim
      title: 印刷照合
      lines[3]:
        - text: 測定間隔を記録
        - text: 6.5 s⁻¹ も照合
        - text: 強制しない
          tone: tip
      badge: 1.7 s
  columns: 3
  caption: "五枚を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。"
  tags[3]: テニスラケット,中間軸,静止投影
  legend[3]{key,label,tone,mark}:
    map,軸写像,info,ω
    flip,反転,warning,"2"
    keep,保存,success,L
  groups[2]:
    - label: 模型
      ids[2]: map,conserve
    - label: 主張
      ids[3]: mid,stable,claim
```

### 手送りレッスン

```toon
frames:
  title: テニスラケットの中間軸（静止）
  numbered: false
  guide: true
  frames[5]:
    - label: 01 軸写像
      checklist:
        sections[1]:
          - heading: 01 軸写像
            items[2]{label,state}:
              "動画の軸1/2/3 は SSIS の (p,q,r) と (Ix,Iy,Iz)",info
              軸1 は横棒で安定、軸2 は中間で不安定、軸3 は柄で安定。,info
    - label: 02 保存
      checklist:
        sections[1]:
          - heading: 02 保存
            items[2]{label,state}:
              トルクなしでは |L| と回転エネルギーが残る,info
              文書化した許容で離散軌道を受け入れる。,info
    - label: 03 中間軸
      checklist:
        sections[1]:
          - heading: 03 中間軸
            items[2]{label,state}:
              軸2 まわりの自転は模型の小さな nudge で ω2 が反転する,info
              1% nudge は動画に印刷されない模型値。,info
    - label: 04 安定軸
      checklist:
        sections[1]:
          - heading: 04 安定軸
            items[2]{label,state}:
              軸1 と軸3 の自転は初期軸の近くに留まる,info
              傾きは保存された L 方向との角。,info
    - label: 05 反転間隔
      checklist:
        sections[1]:
          - heading: 05 反転間隔
            items[2]{label,state}:
              測定した反転間隔を印刷 1.7 s と比べる,info
              模型を 1.7 s に合わせていない。λ の印刷 6.5 s⁻¹ も照合だけ。,info
```

### 同一時刻の軸

```toon
frames:
  title: テニスラケットの中間軸（静止）
  numbered: false
  tabs: true
  frames[5]:
    - label: 01 軸写像
      checklist:
        sections[1]:
          - heading: 01 軸写像
            items[2]{label,state}:
              "動画の軸1/2/3 は SSIS の (p,q,r) と (Ix,Iy,Iz)",info
              軸1 は横棒で安定、軸2 は中間で不安定、軸3 は柄で安定。,info
    - label: 02 保存
      checklist:
        sections[1]:
          - heading: 02 保存
            items[2]{label,state}:
              トルクなしでは |L| と回転エネルギーが残る,info
              文書化した許容で離散軌道を受け入れる。,info
    - label: 03 中間軸
      checklist:
        sections[1]:
          - heading: 03 中間軸
            items[2]{label,state}:
              軸2 まわりの自転は模型の小さな nudge で ω2 が反転する,info
              1% nudge は動画に印刷されない模型値。,info
    - label: 04 安定軸
      checklist:
        sections[1]:
          - heading: 04 安定軸
            items[2]{label,state}:
              軸1 と軸3 の自転は初期軸の近くに留まる,info
              傾きは保存された L 方向との角。,info
    - label: 05 反転間隔
      checklist:
        sections[1]:
          - heading: 05 反転間隔
            items[2]{label,state}:
              測定した反転間隔を印刷 1.7 s と比べる,info
              模型を 1.7 s に合わせていない。λ の印刷 6.5 s⁻¹ も照合だけ。,info
```

### ω と傾きのコマ

```toon
frames:
  title: 中間軸の ω と傾き
  numbered: false
  guide: true
  frames[3]:
    - label: 始点
      checklist:
        sections[1]:
          - heading: 始点
            items[3]{label,state}:
              ω2 / rad·s⁻¹  12.566371,info
              tilt2_deg  0.320853,info
              tilt1_deg  89.679147,info
    - label: 初回反転
      checklist:
        sections[1]:
          - heading: 初回反転
            items[3]{label,state}:
              ω2 / rad·s⁻¹  -0.053198,info
              tilt2_deg  90.242552,info
              tilt1_deg  56.361269,info
    - label: t=1.5 s
      checklist:
        sections[1]:
          - heading: t=1.5 s
            items[3]{label,state}:
              ω2 / rad·s⁻¹  -12.55584,info
              tilt2_deg  177.632322,info
              tilt1_deg  88.661766,info
```

### 安定軸と中間軸

```toon
compare:
  title: 安定軸と中間軸
  sides[2]:
    - label: 軸1（安定）
      body:
        checklist:
          sections[1]:
            - heading: 軸1（安定）
              items[2]{label,state}:
                max_tilt_deg  1.02303,info
                max_|L|_err / kg·m²·s⁻¹  3.197442310920451e-14,info
      tone: success
      verdict: 初期軸の近く
    - label: 軸2（中間）
      body:
        checklist:
          sections[1]:
            - heading: 軸2（中間）
              items[2]{label,state}:
                max_tilt_deg  179.679147,info
                mean_flip_s  1.820667,info
      tone: warning
      verdict: ω2 が反転
  caption: 同じ I と 2 turns/s。軸1 は傾きが小さく、軸2 は ω2 が反転して傾きが約 180° まで行く。
```

### 残差 bento

```toon
bento:
  title: 保存と傾きの残差
  cards[3]:
    - id: l
      label: |Δ|L||
      body:
        checklist:
          sections[1]:
            - heading: |Δ|L||（kg·m²·s⁻¹）
              items[3]{label,state}:
                軸2  5.333689045983192e-11 kg·m²·s⁻¹,info
                軸1  3.197442310920451e-14 kg·m²·s⁻¹,info
                軸3  1.2967404927621828e-13 kg·m²·s⁻¹,info
      tone: accent
    - id: ke
      label: |ΔT|
      body:
        checklist:
          sections[1]:
            - heading: |ΔT|（J）
              items[3]{label,state}:
                軸2  6.702478572151449e-10 J,info
                軸1  4.405364961712621e-13 J,info
                軸3  1.2363443602225743e-12 J,info
    - id: tilt
      label: 最大傾き
      body:
        checklist:
          sections[1]:
            - heading: 最大傾き（deg）
              items[3]{label,state}:
                軸2  179.6791465916563 deg,info
                軸1  1.0230301886679471 deg,info
                軸3  0.37366282964213304 deg,info
  columns: 3
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.tennis_racket
python -m unittest discover -s tests -p 'test_tennis_racket.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
