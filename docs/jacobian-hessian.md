# ヤコビアン・ヘッセ・Newton（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の残差と静止投影だけを置く。
> Aoi `main` の `research/vector-derivatives` と `research/calculus-topics` は曲線座標と微積分の族を扱うが、
> この鉢・`H_f = J_∇f`・Newton の命題フォルダはまだ無い。名前だけの再利用はしない。

二本の短い動画から、**静止で検査できる主張だけ**を取る。
[Jacobian vs Hessian](https://x.com/codek_tv/status/2134125322476077114) と
[The Hessian is just the Jacobian of the gradient](https://x.com/matheorems/status/2134314486756728968)。
アニメーションエンジンや中割は置かない。

鉢は f(x,y)=x⁴/24 + x² − 2xy + (5/2)y²。勾配は等高線に直交する。
ヘッセは勾配のヤコビアンと同じ 2×2 である。キャプションは Newton が 3 歩で底へ着くと言うが、
動画は座標を印刷しない。模型の始点は動画の測定ではない。

ヤコビアン対ヘッセの動画は、ある一点で
H_f(p)=J_∇f(p)=[[0.11, 0.15],[0.15, 0.15]] と鞍点の固有値 −0.03・0.28 を印刷する。
印刷 det J = 0.40 と有限の A'/A = 0.45 は近いが、同じ量としては定義しない。

## 数値受け入れ

文書化した点 (1.2, 0.5) で、勾配の刻み 1e-6、ヘッセの刻み 1e-4 の中心差分を解析微分と比べる。
同じ点で H と J_∇f が許容内で一致することを見る。物理の閉形式も SSIS モジュールも置かない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 有限差分勾配の最大誤差 | 1.113e-10 |
| 有限差分ヘッセの最大誤差 | 1.920e-08 |
| \|H − J_∇f\| 最大 | 3.215e-10 |
| Newton 3 歩後の \|∇f\| | 2.322e-05 |
| Newton 3 歩で底に近い | true |
| 模型始点は動画測定か | false |
| 印刷 H と J_∇f の差 | `< 1e-12` |
| 印刷 det J | 0.40 |
| 印刷 A'/A | 0.45 |
| \|det J − A'/A\| | 0.05 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。動画の未知の場 F は復元しない。

## 計算条件

- 有限差分の点: (1.2, 0.5)
- 勾配の刻み 1e-6、ヘッセの刻み 1e-4
- Newton / 勾配降下の模型始点: (1.6, 1.1)。動画の測定ではない
- 勾配降下の歩幅 α = 0.12、比較は同じ始点から 3 歩
- ヘッセ短編が印刷する鉢の行列 [[4, −2], [−2, 5]] は静止観測。点 p の座標は印刷されない

### 段階

- **01 鉢**: f(x,y)=x⁴/24 + x² − 2xy + (5/2)y² / 一本の関数が勾配・ヤコビアン・ヘッセを載せる。
- **02 勾配**: ∇f は等高線に直交して上る向き / 有限差分と解析勾配を文書化した点で比べる。
- **03 ヤコビアン**: J_F は微小円を楕円へ写す一次近似 / 勾配のヤコビアン J_∇f を同じ格子で取る。
- **04 ヘッセ**: H_f = J_∇f（f が C²） / 印刷された一組の行列は静止観測として残す。
- **05 Newton**: x ← x − H⁻¹ ∇f / 動画は座標を出さない。模型の始点だけを使う。

[計算コード](../fluidlib/jacobian_hessian_sim.py)

## 静止投影（アニメーションなし）

段階は番号付き `card-board` と手送り `guide`、Newton と勾配降下の軌跡は `spatial`、3 歩の対比と印刷 det J / A'/A は `compare`、反復と印刷行列は `state_frames` で残す。GIF 系列や再生ループは書かない。theme: auto は Pages 側。

### Newton の折れ線

```toon
spatial:
  title: Newton 反復（模型の始点）
  x_title: x
  y_title: y
  anchors:
    "模型始点"[2]: 1.6,1.1
    "3歩後"[2]: 0.000019347200797076303,0.000007738880318831909
  elements[1]:
    - type: polyline
      name: Newton
      points[5]:
        - [2]: 1.6,1.1
        - [2]: 0.5505376344086024,0.2202150537634412
        - [2]: 0.04115371079805075,0.016461484319220232
        - [2]: 0.000019347200797076303,0.000007738880318831909
        - [2]: 2.01164565148855e-15,8.046575829690622e-16
```

### Newton と勾配降下

```toon
spatial:
  title: Newton と勾配降下（模型の始点）
  x_title: x
  y_title: y
  anchors:
    "模型始点"[2]: 1.6,1.1
    "Newton 終点"[2]: 2.01164565148855e-15,8.046575829690622e-16
    "勾配降下の終点"[2]: 0.522520715933372,0.2649512052510874
  elements[2]:
    - type: polyline
      name: Newton
      points[5]:
        - [2]: 1.6,1.1
        - [2]: 0.5505376344086024,0.2202150537634412
        - [2]: 0.04115371079805075,0.016461484319220232
        - [2]: 0.000019347200797076303,0.000007738880318831909
        - [2]: 2.01164565148855e-15,8.046575829690622e-16
    - type: polyline
      name: 勾配降下
      points[9]:
        - [2]: 1.6,1.1
        - [2]: 1.39808,0.8240000000000001
        - [2]: 1.2056462824839578,0.6651392
        - [2]: 1.0408744448846432,0.5554107877961498
        - [2]: 0.9018090914803973,0.47197418189077434
        - [2]: 0.7839806144826771,0.4052238547116051
        - [2]: 0.6834419009654146,0.35024488936048453
        - [2]: 0.5970900019197087,0.3041240119758933
        - [2]: 0.522520715933372,0.2649512052510874
```

### 段階カード

```toon
"card-board":
  title: ヤコビアン・ヘッセ・Newton の静止段階
  numbered: true
  layout: grid
  cards[5]:
    - id: bowl
      title: 鉢
      lines[3]:
        - text: x⁴/24 + x² − 2xy + (5/2)y²
        - text: 最小は原点
        - text: 数学命題は Aoi
          tone: tip
      badge: f
    - id: grad
      title: 勾配
      lines[3]:
        - text: 等高線に直交
        - text: 有限差分と解析
        - text: 文書化した点
          tone: tip
      badge: ∇f
    - id: jac
      title: ヤコビアン
      lines[3]:
        - text: 円を楕円へ
        - text: J_∇f
        - text: det J と A'/A は別量
          tone: tip
      badge: J
    - id: hess
      title: ヘッセ
      lines[3]:
        - text: H_f = J_∇f
        - text: 印刷行列の一組
        - text: 鞍点の固有値
          tone: tip
      badge: H
      badge_tone: success
    - id: newton
      title: Newton
      lines[3]:
        - text: 模型の始点
        - text: 動画座標は未印刷
        - text: 勾配降下と比較
          tone: tip
      badge: 3歩
  columns: 3
  caption: "段階を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。"
  tags[3]: ヤコビアン,ヘッセ,Newton
  legend[3]{key,label,tone,mark}:
    grad,勾配,info,∇
    hess,ヘッセ,success,H
    newton,Newton,warning,N
  groups[2]:
    - label: 微分
      ids[3]: bowl,grad,jac
    - label: 二次と反復
      ids[2]: hess,newton
```

### 手送りレッスン

```toon
frames:
  title: ヤコビアンとヘッセと Newton
  numbered: false
  guide: true
  frames[5]:
    - label: 01 鉢
      checklist:
        sections[1]:
          - heading: 01 鉢
            items[2]{label,state}:
              "f(x,y)=x⁴/24 + x² − 2xy + (5/2)y²",info
              一本の関数が勾配・ヤコビアン・ヘッセを載せる。,info
    - label: 02 勾配
      checklist:
        sections[1]:
          - heading: 02 勾配
            items[2]{label,state}:
              ∇f は等高線に直交して上る向き,info
              有限差分と解析勾配を文書化した点で比べる。,info
    - label: 03 ヤコビアン
      checklist:
        sections[1]:
          - heading: 03 ヤコビアン
            items[2]{label,state}:
              J_F は微小円を楕円へ写す一次近似,info
              勾配のヤコビアン J_∇f を同じ格子で取る。,info
    - label: 04 ヘッセ
      checklist:
        sections[1]:
          - heading: 04 ヘッセ
            items[2]{label,state}:
              H_f = J_∇f（f が C²）,info
              印刷された一組の行列は静止観測として残す。,info
    - label: 05 Newton
      checklist:
        sections[1]:
          - heading: 05 Newton
            items[2]{label,state}:
              x ← x − H⁻¹ ∇f,info
              動画は座標を出さない。模型の始点だけを使う。,info
```

### Newton 反復

```toon
frames:
  title: Newton 反復（模型の始点）
  numbered: false
  guide: true
  frames[4]:
    - label: 模型始点
      checklist:
        sections[1]:
          - heading: 模型始点
            items[4]{label,state}:
              x  1.6,info
              y  1.1,info
              f  2.338066666667,info
              |∇f|  2.849801240633,info
    - label: Newton 1 歩
      checklist:
        sections[1]:
          - heading: Newton 1 歩
            items[4]{label,state}:
              x  0.550537634409,info
              y  0.220215053763,info
              f  0.185682702585,info
              |∇f|  0.688455724676,info
    - label: Newton 2 歩
      checklist:
        sections[1]:
          - heading: Newton 2 歩
            items[4]{label,state}:
              x  0.041153710798,info
              y  0.016461484319,info
              f  0.001016296263,info
              |∇f|  0.04939606947,info
    - label: Newton 3 歩
      checklist:
        sections[1]:
          - heading: Newton 3 歩
            items[4]{label,state}:
              x  1.9347201e-05,info
              y  7.73888e-06,info
              f  2.25e-10,info
              |∇f|  2.3216641e-05,info
```

### Newton と勾配降下の対比

```toon
compare:
  title: Newton 3 歩と勾配降下 3 歩
  sides[2]:
    - label: Newton 3 歩
      body:
        checklist:
          sections[1]:
            - heading: Newton 3 歩
              items[4]{label,state}:
                x  1.9347201e-05,info
                y  7.73888e-06,info
                f  2.25e-10,info
                |∇f|  2.3216641e-05,info
      tone: info
      verdict: 底に近い
    - label: 勾配降下 3 歩
      body:
        checklist:
          sections[1]:
            - heading: 勾配降下 3 歩
              items[4]{label,state}:
                x  1.040874444885,info
                y  0.555410787796,info
                f  0.747304929294,info
                |∇f|  1.351461136307,info
      tone: warning
      verdict: まだ途中
  caption: 始点は模型であり、動画の測定ではない。同じ模型始点から 3 歩進めたときの |∇f| を並べる。
```

### 印刷行列の対

```toon
frames:
  title: 印刷された H_f(p) と J_∇f(p)
  numbered: false
  guide: true
  frames[2]:
    - label: 印刷 H_f(p)
      checklist:
        sections[1]:
          - heading: 印刷 H_f(p)
            items[6]{label,state}:
              H11  0.11,info
              H12  0.15,info
              H21  0.15,info
              H22  0.15,info
              λ1  -0.03,info
              λ2  0.28,info
    - label: 印刷 J_∇f(p)
      checklist:
        sections[1]:
          - heading: 印刷 J_∇f(p)
            items[6]{label,state}:
              H11  0.11,info
              H12  0.15,info
              H21  0.15,info
              H22  0.15,info
              λ1  -0.03,info
              λ2  0.28,info
```

### det J と A'/A

```toon
compare:
  title: 印刷 det J と有限の A'/A
  sides[2]:
    - label: 印刷 det J
      body:
        checklist:
          sections[1]:
            - heading: 印刷 det J
              items[1]{label,state}:
                値  0.4,info
      tone: info
      verdict: ヤコビアンの行列式
    - label: 印刷 A'/A
      body:
        checklist:
          sections[1]:
            - heading: 印刷 A'/A
              items[1]{label,state}:
                値  0.45,info
      tone: warning
      verdict: 有限面積比
  caption: 動画は det J = 0.40 と A'/A = 0.45 を並べる。近い値だが、同じ量としては定義しない。
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.jacobian_hessian
python -m unittest discover -s tests -p 'test_jacobian_hessian.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
