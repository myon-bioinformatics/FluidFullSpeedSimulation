# 糸がピンと張った瞬間（静止投影）

短い動画 [糸がピンと張った瞬間、2つの球はどう動く？](https://www.youtube.com/shorts/RuNayGfQ698)
（2016 東大理系: 質量 m と 3m の二球を軽い糸でつなぐ）から、**静止で検査できる主張だけ**を取る。
糸が張った瞬間は弾性撃力（コメントの跳ね返り定数 1）として扱う。アニメーションエンジンや中割は置かない。

張る直前は上球が速さ v1 で上昇し、下球は静止。直後は u1=−v1/2、u2=v1/2。
重心速度 v1/4 は変わらず、そのあと糸は再びたるむ。

## 数値受け入れ

閉形式と弾性衝突の正本は SSIS `taut_string_reference`（`taut_impulse_via_collision` は
`collide_spheres` の e=1）。運動量・運動エネルギー・重心速度の保存、試験の速さ、撃力後のたるみを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| u1（弾性・衝突経由） | -1 m/s |
| u2（弾性・衝突経由） | 1 m/s |
| \|u1 − 弾性閉形式\| | `< 1e-12` m/s |
| \|u2 − 弾性閉形式\| | `< 1e-12` m/s |
| \|Δ運動量\| | `< 1e-12` kg·m/s |
| \|ΔKE\| | `< 1e-12` J |
| \|Δ重心速度\| | `< 1e-12` m/s |
| \|u1 − (−v1/2)\| | `< 1e-12` m/s |
| \|u2 − v1/2\| | `< 1e-12` m/s |
| 撃力後に糸がたるむ | true |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。壁衝突と二体ばねは別模型として残す。

## 計算条件

- 質量: 上球 1 kg、下球 3 kg（試験の m と 3m）
- 張る直前: v1 = 2 m/s、v2 = 0 m/s
- 糸の自然長 1 m、時間刻み 0.05 s、張る前 4 歩・張ったあと 4 歩
- 観測は既存格子点のみ。撃力は張った瞬間の離散イベント

### 段階

- **01 たるんだ糸**: 上球 m が速さ v1 で上昇、下球 3m は静止 / 糸はまだ張っておらず、間隔は自然長より短い。
- **02 ピンと張る**: 間隔が自然長に達した瞬間を弾性撃力（跳ね返り定数 1） / 運動量と力学的エネルギーを保存する撃力として扱う。
- **03 直後の速さ**: u1 = −v1/2、u2 = v1/2 / 重心速度 v1/4 は変わらない。
- **04 再びたるむ**: 直後は上球が下向き、下球が上向き / 間隔が縮むので糸は再びたるむ。

[計算コード](../fluidlib/taut_string_sim.py)

## 静止投影（アニメーションなし）

段階は番号付き `card-board` と手送り `guide`、張る直前と直後の高さと速さは `spatial`、弾性 e=1 と共通速度は `compare`、観測は `state_frames` で残す。GIF 系列や再生ループは書かない。

### 張る直前

```toon
spatial:
  title: ピンと張る直前
  x_title: "球（上=0, 下=1）"
  y_title: 高さ / m
  anchors:
    "上"[2]: 0,1
    "下"[2]: 1,0
    "糸長"[2]: 0.5,1
  elements[3]:
    - type: polyline
      name: 糸
      points[2]:
        - [2]: 0,1
        - [2]: 1,0
    - type: polyline
      name: 上球の速度
      points[2]:
        - [2]: 0,1
        - [2]: 0,1.3
    - type: polyline
      name: 下球の速度
      points[2]:
        - [2]: 1,0
        - [2]: 1,0
```

### 弾性撃力の直後

```toon
spatial:
  title: 弾性撃力の直後
  x_title: "球（上=0, 下=1）"
  y_title: 高さ / m
  anchors:
    "上"[2]: 0,1
    "下"[2]: 1,0
    "糸長"[2]: 0.5,1
  elements[3]:
    - type: polyline
      name: 糸
      points[2]:
        - [2]: 0,1
        - [2]: 1,0
    - type: polyline
      name: 上球の速度
      points[2]:
        - [2]: 0,1
        - [2]: 0,0.85
    - type: polyline
      name: 下球の速度
      points[2]:
        - [2]: 1,0
        - [2]: 1,0.15
```

### 段階カード

```toon
"card-board":
  title: 糸がピンと張った瞬間の段階
  numbered: true
  layout: grid
  cards[4]:
    - id: slack
      title: たるんだ糸
      lines[3]:
        - text: 上球 m が v1 で上昇
        - text: 下球 3m は静止
        - text: 間隔 < 自然長
          tone: tip
      badge: slack
    - id: taut
      title: ピンと張る
      lines[3]:
        - text: 弾性撃力
        - text: 運動量と KE を保存
        - text: 跳ね返り定数 1
          tone: tip
      badge: e=1
    - id: after
      title: 直後の速さ
      lines[3]:
        - text: u1 = −v1/2
        - text: u2 = v1/2
        - text: 重心は v1/4
          tone: tip
      badge: u
      badge_tone: success
    - id: slack2
      title: 再びたるむ
      lines[3]:
        - text: 上は下向き、下は上向き
        - text: 間隔が縮む
        - text: 撃力のあと
          tone: tip
      badge: slack
  columns: 4
  caption: 短い動画の段階を静止カードに並べた。GIF 系列や再生ループは書かない。
  tags[3]: 東大2016,糸,保存則
  legend[3]{key,label,tone,mark}:
    m,上球 m,info,m
    3m,下球 3m,warning,3m
    e,弾性撃力,success,"1"
  groups[2]:
    - label: 張る前
      ids[2]: slack,taut
    - label: 張ったあと
      ids[2]: after,slack2
```

### 手送りレッスン

```toon
frames:
  title: 糸がピンと張った瞬間
  numbered: false
  guide: true
  frames[4]:
    - label: 01 たるんだ糸
      checklist:
        sections[1]:
          - heading: 01 たるんだ糸
            items[2]{label,state}:
              上球 m が速さ v1 で上昇、下球 3m は静止,info
              糸はまだ張っておらず、間隔は自然長より短い。,info
    - label: 02 ピンと張る
      checklist:
        sections[1]:
          - heading: 02 ピンと張る
            items[2]{label,state}:
              間隔が自然長に達した瞬間を弾性撃力（跳ね返り定数 1）,info
              運動量と力学的エネルギーを保存する撃力として扱う。,info
    - label: 03 直後の速さ
      checklist:
        sections[1]:
          - heading: 03 直後の速さ
            items[2]{label,state}:
              u1 = −v1/2、u2 = v1/2,info
              重心速度 v1/4 は変わらない。,info
    - label: 04 再びたるむ
      checklist:
        sections[1]:
          - heading: 04 再びたるむ
            items[2]{label,state}:
              直後は上球が下向き、下球が上向き,info
              間隔が縮むので糸は再びたるむ。,info
```

### 観測コマ

```toon
frames:
  title: 糸の撃力の観測
  numbered: false
  guide: true
  frames[3]:
    - label: 張る直前
      checklist:
        sections[1]:
          - heading: 張る直前
            items[5]{label,state}:
              上球の速さ / m·s⁻¹  2.0,info
              下球の速さ / m·s⁻¹  0.0,info
              運動量 / kg·m·s⁻¹  2.0,info
              運動エネルギー / J  2.0,info
              重心速度 / m·s⁻¹  0.5,info
    - label: 弾性撃力の直後
      checklist:
        sections[1]:
          - heading: 弾性撃力の直後
            items[5]{label,state}:
              上球の速さ / m·s⁻¹  -1.0,info
              下球の速さ / m·s⁻¹  1.0,info
              運動量 / kg·m·s⁻¹  2.0,info
              運動エネルギー / J  2.0,info
              重心速度 / m·s⁻¹  0.5,info
    - label: 再びたるむ
      checklist:
        sections[1]:
          - heading: 再びたるむ
            items[5]{label,state}:
              上球の速さ / m·s⁻¹  -1.0,info
              下球の速さ / m·s⁻¹  1.0,info
              運動量 / kg·m·s⁻¹  2.0,info
              運動エネルギー / J  2.0,info
              重心速度 / m·s⁻¹  0.5,info
```

### 弾性と共通速度

```toon
compare:
  title: 弾性撃力と共通速度
  sides[2]:
    - label: 弾性 e=1
      body:
        checklist:
          sections[1]:
            - heading: 弾性 e=1
              items[3]{label,state}:
                u1 / m·s⁻¹  -1.0,info
                u2 / m·s⁻¹  1.0,info
                KE / J  2.0,info
      tone: info
      verdict: KE 保存
    - label: 共通速度 v_cm
      body:
        checklist:
          sections[1]:
            - heading: 共通速度 v_cm
              items[3]{label,state}:
                u1 / m·s⁻¹  0.5,info
                u2 / m·s⁻¹  0.5,info
                KE / J  0.5,info
      tone: warning
      verdict: KE 減少
  caption: e=1 は KE を保つ。共通速度 v1/4 は運動量だけ合わせ、KE が減る。
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.taut_string
python -m unittest discover -s tests -p 'test_taut_string.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
