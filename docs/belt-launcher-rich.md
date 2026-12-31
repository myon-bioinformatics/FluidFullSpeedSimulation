# 発射機ベルトの離散受入（静止投影）

[発射機を繋げて夢の無限連射マシンを作ってみた！](https://www.youtube.com/shorts/iNmowwAD5oY)
から、**静止で検査できる主張だけ**を取る。手回し不要のモータ駆動ベルト、傾斜マガジン、
逆勾配トリガ、有限弾倉。巻き戻しの散乱は詰まりゲートとして残す。
アニメーションエンジンや中割は置かない。タイトルの無限連射は、空倉後に fired が
magazine で止まることで否定する。

この原稿は段階を番号付きカードと手送りコマ、残弾の階段とベルト位置を `spatial`、
有限と無限を `compare` で残す。

## 数値受け入れ

閉形式の正本は SSIS `belt_launcher_reference`（1 発の飛距離は `spring_launch_reference`）。
fired + remaining = magazine、隣り合う発射の遅れ T、空倉後の追加発射 0、
急な送りの詰まりで fired が増えないことを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| マガジン容量 | 12 |
| 最終 fired | 12 |
| 最終 remaining | 0 |
| 保存誤差 最大 | `< 1e-12` |
| 遅れ T 残差 最大 | `< 1e-12` s |
| 格子上の遅れ残差 最大 | `< 1e-12` s |
| 空倉後の追加発射 | 0 |
| 無限連射を否定 | True |
| 詰まり時 fired | 0 |
| 1 発 Verlet 相対エネルギー誤差 | 4.352e-07 |
| 1 発 \|閉形式飛距離 − Verlet\| | 3.547e-07 m |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。実機のモータ曲線や弾の空気抵抗は扱わない。

## 計算条件

- マガジン: 12 発（ショートの有限レール。SSIS 既定 30 発も有限）
- ω = 2 rad/s、pitch = 0.032 m、sprocket r = 0.016 m → T = 1 s
- 送り角 32°、許容 40°。詰まり例は 55°（等号は詰まらない）
- 格子 dt = 0.1 s。観測は既存格子点のみ。空倉後 2 s まで保持

### 機構の段階

- **01 有限弾倉**: 傾斜レールの灰色弾は数えられる / 無限連射の主張を、空倉後の fired 頭打ちで否定する。
- **02 モータ送り**: ベルト速さ v = ω r / 周期 T = pitch / v。手回しは要らない。
- **03 等遅延**: 発射時刻 t_k = t0 + k T / 既存格子点だけで遅れ T を受入。中割はしない。
- **04 保存**: fired + remaining + jammed = magazine / 空倉では remaining=0、fired=magazine。
- **05 詰まり**: 送り角が許容より急なら給弾しない / fired は増えず、残弾はマガジンに残る。

[計算コード](../fluidlib/belt_launcher_sim.py)

## 静止投影（アニメーションなし）

段階は番号付き `card-board` と手送り `guide`、残弾とベルト位置は `spatial`、有限マガジンと無限連射の主張は `compare`、保存は `bento` / `state_frames` で残す。GIF 系列や再生ループは書かない。theme: auto は Pages 側。

### 残弾の階段

```toon
spatial:
  title: 残弾と時刻（有限マガジン）
  x_title: t / s
  y_title: remaining / 発
  anchors:
    "初弾"[2]: 0,11
    "空"[2]: 11,0
  elements[1]:
    - type: polyline
      name: remaining
      points[131]:
        - [2]: 0,11
        - [2]: 0.1,11
        - [2]: 0.2,11
        - [2]: 0.30000000000000004,11
        - [2]: 0.4,11
        - [2]: 0.5,11
        - [2]: 0.6000000000000001,11
        - [2]: 0.7000000000000001,11
        - [2]: 0.8,11
        - [2]: 0.9,11
        - [2]: 1,10
        - [2]: 1.1,10
        - [2]: 1.2000000000000002,10
        - [2]: 1.3,10
        - [2]: 1.4000000000000001,10
        - [2]: 1.5,10
        - [2]: 1.6,10
        - [2]: 1.7000000000000002,10
        - [2]: 1.8,10
        - [2]: 1.9000000000000001,10
        - [2]: 2,9
        - [2]: 2.1,9
        - [2]: 2.2,9
        - [2]: 2.3000000000000003,9
        - [2]: 2.4000000000000004,9
        - [2]: 2.5,9
        - [2]: 2.6,9
        - [2]: 2.7,9
        - [2]: 2.8000000000000003,9
        - [2]: 2.9000000000000004,9
        - [2]: 3,8
        - [2]: 3.1,8
        - [2]: 3.2,8
        - [2]: 3.3000000000000003,8
        - [2]: 3.4000000000000004,8
        - [2]: 3.5,8
        - [2]: 3.6,8
        - [2]: 3.7,8
        - [2]: 3.8000000000000003,8
        - [2]: 3.9000000000000004,8
        - [2]: 4,7
        - [2]: 4.1000000000000005,7
        - [2]: 4.2,7
        - [2]: 4.3,7
        - [2]: 4.4,7
        - [2]: 4.5,7
        - [2]: 4.6000000000000005,7
        - [2]: 4.7,7
        - [2]: 4.800000000000001,7
        - [2]: 4.9,7
        - [2]: 5,6
        - [2]: 5.1000000000000005,6
        - [2]: 5.2,6
        - [2]: 5.300000000000001,6
        - [2]: 5.4,6
        - [2]: 5.5,6
        - [2]: 5.6000000000000005,6
        - [2]: 5.7,6
        - [2]: 5.800000000000001,6
        - [2]: 5.9,6
        - [2]: 6,5
        - [2]: 6.1000000000000005,5
        - [2]: 6.2,5
        - [2]: 6.300000000000001,5
        - [2]: 6.4,5
        - [2]: 6.5,5
        - [2]: 6.6000000000000005,5
        - [2]: 6.7,5
        - [2]: 6.800000000000001,5
        - [2]: 6.9,5
        - [2]: 7,4
        - [2]: 7.1000000000000005,4
        - [2]: 7.2,4
        - [2]: 7.300000000000001,4
        - [2]: 7.4,4
        - [2]: 7.5,4
        - [2]: 7.6000000000000005,4
        - [2]: 7.7,4
        - [2]: 7.800000000000001,4
        - [2]: 7.9,4
        - [2]: 8,3
        - [2]: 8.1,3
        - [2]: 8.200000000000001,3
        - [2]: 8.3,3
        - [2]: 8.4,3
        - [2]: 8.5,3
        - [2]: 8.6,3
        - [2]: 8.700000000000001,3
        - [2]: 8.8,3
        - [2]: 8.9,3
        - [2]: 9,2
        - [2]: 9.1,2
        - [2]: 9.200000000000001,2
        - [2]: 9.3,2
        - [2]: 9.4,2
        - [2]: 9.5,2
        - [2]: 9.600000000000001,2
        - [2]: 9.700000000000001,2
        - [2]: 9.8,2
        - [2]: 9.9,2
        - [2]: 10,1
        - [2]: 10.100000000000001,1
        - [2]: 10.200000000000001,1
        - [2]: 10.3,1
        - [2]: 10.4,1
        - [2]: 10.5,1
        - [2]: 10.600000000000001,1
        - [2]: 10.700000000000001,1
        - [2]: 10.8,1
        - [2]: 10.9,1
        - [2]: 11,0
        - [2]: 11.100000000000001,0
        - [2]: 11.200000000000001,0
        - [2]: 11.3,0
        - [2]: 11.4,0
        - [2]: 11.5,0
        - [2]: 11.600000000000001,0
        - [2]: 11.700000000000001,0
        - [2]: 11.8,0
        - [2]: 11.9,0
        - [2]: 12,0
        - [2]: 12.100000000000001,0
        - [2]: 12.200000000000001,0
        - [2]: 12.3,0
        - [2]: 12.4,0
        - [2]: 12.5,0
        - [2]: 12.600000000000001,0
        - [2]: 12.700000000000001,0
        - [2]: 12.8,0
        - [2]: 12.9,0
        - [2]: 13,0
```

### ベルト位置と発射番号

```toon
spatial:
  title: ベルト位置と発射番号
  x_title: shot index
  y_title: belt position / m
  anchors:
    "0"[2]: 0,0
    "最終"[2]: 11,0.352
  elements[1]:
    - type: polyline
      name: belt vs shot
      points[12]:
        - [2]: 0,0
        - [2]: 1,0.032
        - [2]: 2,0.064
        - [2]: 3,0.096
        - [2]: 4,0.128
        - [2]: 5,0.16
        - [2]: 6,0.192
        - [2]: 7,0.224
        - [2]: 8,0.256
        - [2]: 9,0.28800000000000003
        - [2]: 10,0.32
        - [2]: 11,0.352
```

### 機構段階カード

```toon
"card-board":
  title: 無限連射マシンの機構段階
  numbered: true
  layout: grid
  cards[5]:
    - id: load
      title: 装填
      lines[3]:
        - text: 傾斜マガジン
        - text: 有限個の弾
        - text: 無限ではない
          tone: tip
      badge: 弾倉
    - id: motor
      title: モータ
      lines[3]:
        - text: 手回し不要
        - text: 等間隔ベルト
        - text: 遅れ T
          tone: tip
      badge: 駆動
    - id: trigger
      title: 逆勾配トリガ
      lines[3]:
        - text: 逆さの斜面
        - text: ばねを外す
        - text: 1 発の飛距離
          tone: tip
      badge: 発射
    - id: empty
      title: 空倉
      lines[3]:
        - text: remaining = 0
        - text: 以後 fired 一定
        - text: 有限
          tone: tip
      badge: 停止
      badge_tone: warning
    - id: jam
      title: 詰まり
      lines[3]:
        - text: 急な送り
        - text: 給弾を止める
        - text: 巻き戻しの散乱
          tone: tip
      badge: ゲート
      badge_tone: warning
  columns: 3
  caption: "段階を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。"
  tags[3]: 発射機ベルト,静止投影,保存則
  legend[3]{key,label,tone,mark}:
    feed,給弾,info,装
    fire,発射,success,射
    stop,停止・詰まり,warning,止
  groups[3]:
    - label: 送り
      ids[2]: load,motor
    - label: 発射
      ids[1]: trigger
    - label: 終わり
      ids[2]: empty,jam
```

### 手送りレッスン

```toon
frames:
  title: 発射機ベルト（静止）
  numbered: false
  guide: true
  frames[5]:
    - label: 01 有限弾倉
      checklist:
        sections[1]:
          - heading: 01 有限弾倉
            items[2]{label,state}:
              傾斜レールの灰色弾は数えられる,info
              無限連射の主張を、空倉後の fired 頭打ちで否定する。,info
    - label: 02 モータ送り
      checklist:
        sections[1]:
          - heading: 02 モータ送り
            items[2]{label,state}:
              ベルト速さ v = ω r,info
              周期 T = pitch / v。手回しは要らない。,info
    - label: 03 等遅延
      checklist:
        sections[1]:
          - heading: 03 等遅延
            items[2]{label,state}:
              発射時刻 t_k = t0 + k T,info
              既存格子点だけで遅れ T を受入。中割はしない。,info
    - label: 04 保存
      checklist:
        sections[1]:
          - heading: 04 保存
            items[2]{label,state}:
              fired + remaining + jammed = magazine,info
              空倉では remaining=0、fired=magazine。,info
    - label: 05 詰まり
      checklist:
        sections[1]:
          - heading: 05 詰まり
            items[2]{label,state}:
              送り角が許容より急なら給弾しない,info
              fired は増えず、残弾はマガジンに残る。,info
```

### 観測コマ

```toon
frames:
  title: 発射機ベルトの観測
  numbered: false
  guide: true
  frames[3]:
    - label: 満載
      checklist:
        sections[1]:
          - heading: 満載
            items[6]{label,state}:
              magazine  12,info
              fired  0,info
              remaining  12,info
              T_s  1.0,info
              保存誤差  0,info
              空倉後の追加発射  0,info
    - label: 空倉
      checklist:
        sections[1]:
          - heading: 空倉
            items[6]{label,state}:
              magazine  12,info
              fired  12,info
              remaining  0,info
              T_s  1.0,info
              保存誤差  0,info
              空倉後の追加発射  0,info
    - label: 詰まり
      checklist:
        sections[1]:
          - heading: 詰まり
            items[6]{label,state}:
              magazine  12,info
              fired  0,info
              remaining  12,info
              T_s  1.0,info
              保存誤差  0,info
              空倉後の追加発射  0,info
```

### 有限と無限の対比

```toon
compare:
  title: 有限マガジンと無限連射の主張
  sides[2]:
    - label: 有限マガジン
      body:
        checklist:
          sections[1]:
            - heading: 有限マガジン
              items[3]{label,state}:
                fired  12,info
                remaining  0,info
                magazine  12,info
      tone: info
      verdict: fired = magazine
    - label: 無限連射の主張
      body:
        checklist:
          sections[1]:
            - heading: 無限連射の主張
              items[3]{label,state}:
                claimed_fired  20,info
                extra  8,info
                magazine  12,info
      tone: warning
      verdict: 成立しない
  caption: 空倉後もベルトは回れるが、発射数は magazine で止まる。
```

### 保存と遅れ

```toon
bento:
  title: 保存と遅れ（最終標本）
  cards[4]:
    - id: fired
      label: 発射済
      body:
        checklist:
          sections[1]:
            - heading: 発射済（発）
              items[1]{label,state}:
                有限  12.0 発,info
    - id: remaining
      label: 残弾
      body:
        checklist:
          sections[1]:
            - heading: 残弾（発）
              items[1]{label,state}:
                有限  0.0 発,info
    - id: jammed
      label: 詰まり
      body:
        checklist:
          sections[1]:
            - heading: 詰まり（発）
              items[1]{label,state}:
                有限  0.0 発,info
    - id: delay
      label: 遅れ T
      body:
        checklist:
          sections[1]:
            - heading: 遅れ T（s）
              items[1]{label,state}:
                有限  1.0 s,info
  columns: 4
```
