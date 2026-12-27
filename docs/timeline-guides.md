# 停止と折り返しをどう読むか

## 連結物体が同じ場所を通るとき

先頭が同じ座標に戻っても、列の形は元に戻るとは限らない。
往路のステップ **9** と復路の **13** で、末尾の位置を比べてみよう。

<!-- chain-area -->
![6点をつないだ列の往復。大きな水色の点が先頭。折り返しで2ステップ静止する。](chain-return.gif)

```toon
frames:
  title: 両端の座標
  numbered: false
  guide: true
  frames[7]:
    - label: 0 出発
      checklist:
        sections[1]:
          - heading: 0 出発
            items[4]{label,state}:
              先頭 x  0.0,info
              先頭 y  0.0,info
              末尾 x  -5.0,info
              末尾 y  0.0,info
      duration_ms: 180
    - label: 9 往路
      checklist:
        sections[1]:
          - heading: 9 往路
            items[4]{label,state}:
              先頭 x  4.05,info
              先頭 y  0.371,info
              末尾 x  -0.859,info
              末尾 y  0.341,info
      duration_ms: 180
    - label: 10 到着
      checklist:
        sections[1]:
          - heading: 10 到着
            items[4]{label,state}:
              先頭 x  4.5,info
              先頭 y  0.0,info
              末尾 x  -0.355,info
              末尾 y  0.413,info
      duration_ms: 180
    - label: 11 停止中
      checklist:
        sections[1]:
          - heading: 11 停止中
            items[4]{label,state}:
              先頭 x  4.5,info
              先頭 y  0.0,info
              末尾 x  -0.355,info
              末尾 y  0.413,info
      duration_ms: 180
    - label: 12 停止終了
      checklist:
        sections[1]:
          - heading: 12 停止終了
            items[4]{label,state}:
              先頭 x  4.5,info
              先頭 y  0.0,info
              末尾 x  -0.355,info
              末尾 y  0.413,info
      duration_ms: 180
    - label: 13 復路
      checklist:
        sections[1]:
          - heading: 13 復路
            items[4]{label,state}:
              先頭 x  4.05,info
              先頭 y  0.371,info
              末尾 x  -0.81,info
              末尾 y  0.253,info
      duration_ms: 180
    - label: 22 帰着
      checklist:
        sections[1]:
          - heading: 22 帰着
            items[4]{label,state}:
              先頭 x  0.0,info
              先頭 y  0.0,info
              末尾 x  1.04,info
              末尾 y  -2.309,info
      duration_ms: 180
```
<!-- /chain-area -->

右が x の正方向、上が y の正方向である。GIFと状態コマは同じ表示領域に置く。GIFでは大きな点が先頭で、静止コマでは先頭と両方の末尾の座標を残す。`duration_ms: 180` はGIFの1コマに対応する表示メタデータであり、自動再生や中割りはしない。線は同じステップ内の棒を結び、ステップ間の軌跡を補間したものではない。
ステップ10で先頭を止めると、11、12でも6点すべてが同じ位置を保つ。
13では先頭が往路と同じ場所を通るが、末尾は往路より下にある。

<!-- chain-rows -->
| ステップ | 状態 | 先頭 x | 先頭 y | 末尾 x | 末尾 y |
|---:|:---|---:|---:|---:|---:|
| 0 | 出発 | 0.000 | 0.000 | -5.000 | 0.000 |
| 9 | 往路 | 4.050 | 0.371 | -0.859 | 0.341 |
| 10 | 到着 | 4.500 | 0.000 | -0.355 | 0.413 |
| 11 | 停止中 | 4.500 | 0.000 | -0.355 | 0.413 |
| 12 | 停止終了 | 4.500 | 0.000 | -0.355 | 0.413 |
| 13 | 復路 | 4.050 | 0.371 | -0.810 | 0.253 |
| 22 | 帰着 | 0.000 | 0.000 | 1.040 | -2.309 |
<!-- /chain-rows -->

### 形が残る理由

各点は直前の配置から、隣の点との距離と曲がり角の制約に従って動く。
先頭の座標だけでは、残りの点の位置は決まらない。
6点を長さ1の棒5本でつなぎ、屈曲角の上限を45°とした。
先頭は x を0.45ずつ進め、振幅1.2の正弦波を半周期たどってから同じ経路を戻る。
座標はモデル単位で、小数第3位まで表示した。質量や慣性は計算していない。

## ダニエル電池で電子の移動が止まるとき

不透過膜では、初回に外部回路を通った電子は **2パケット**。その後は累計が増えない。
隔膜なしでは最初から0パケットである。どちらも水平な線になるので、最初の2ステップに注目したい。

<!-- cell-area -->
![横軸は計算ステップ、縦軸は外部電子の累計。多孔質膜の線だけが20ステップまで伸び続ける。](cell-transfer.gif)

```toon
"multi-series":
  title: 外部回路を通った電子の累計
  axes[2:]{label,unit,type}:
    x: 計算ステップ,"",discrete
    y: 外部回路を通った電子の累計,パケット,continuous
  series[3]:
    - name: 隔膜なし
      x[21]: 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20
      y[21]: 0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
    - name: 不透過膜
      x[21]: 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20
      y[21]: 0,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    - name: 多孔質膜
      x[21]: 0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20
      y[21]: 0,4,8,12,16,20,24,28,32,36,40,44,48,52,56,60,64,68,72,76,80
```

```toon
frames:
  title: 外部回路を通った電子の累計
  numbered: false
  guide: true
  frames[5]:
    - label: "0"
      terminal:
        title: 外部回路を通った電子の累計
        frames[1]:
          - label: 計算ステップ 0
            lines[3]: 隔膜なし  0 パケット,不透過膜  0 パケット,多孔質膜  0 パケット
      duration_ms: 180
    - label: "1"
      terminal:
        title: 外部回路を通った電子の累計
        frames[1]:
          - label: 計算ステップ 1
            lines[3]: 隔膜なし  0 パケット,不透過膜  2 パケット,多孔質膜  4 パケット
      duration_ms: 180
    - label: "2"
      terminal:
        title: 外部回路を通った電子の累計
        frames[1]:
          - label: 計算ステップ 2
            lines[3]: 隔膜なし  0 パケット,不透過膜  2 パケット,多孔質膜  8 パケット
      duration_ms: 180
    - label: "10"
      terminal:
        title: 外部回路を通った電子の累計
        frames[1]:
          - label: 計算ステップ 10
            lines[3]: 隔膜なし  0 パケット,不透過膜  2 パケット,多孔質膜  40 パケット
      duration_ms: 180
    - label: "20"
      terminal:
        title: 外部回路を通った電子の累計
        frames[1]:
          - label: 計算ステップ 20
            lines[3]: 隔膜なし  0 パケット,不透過膜  2 パケット,多孔質膜  80 パケット
      duration_ms: 180
```
<!-- /cell-area -->

GIF・タイムライン図・GIF対応の静止コマは同じ表示領域に載せる。GIFでは黄色が隔膜なし、緑が不透過膜、水色が多孔質膜である。GIFの線は点の順番をたどる案内で、タイムライン図と静止コマは記録された点だけを置く。各コマの `duration_ms: 180` はGIFの表示間隔に対応するだけで、自動再生はしない。ステップの間に電荷がどう変わったかは、この出力では分からない。表の単位は電子パケットである。

<!-- cell-rows -->
| ステップ | 隔膜なし [パケット] | 不透過膜 [パケット] | 多孔質膜 [パケット] |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 1 | 0 | 2 | 4 |
| 2 | 0 | 2 | 8 |
| 10 | 0 | 2 | 40 |
| 20 | 0 | 2 | 80 |
<!-- /cell-rows -->

### 累計と各ステップの違い

隔膜なしでは両液が混ざり、モデル上の反応は外部回路を経由しない。
不透過膜では初回に生じた電荷の偏りが残る。多孔質膜ではイオンの移動で偏りが解消され、毎回4パケットずつ増える。
初期の亜鉛金属は100パケット、銅金属は20パケット、亜鉛イオンと銅イオンは各40パケットとした。
この離散モデルには実時間の設定がないため、表からアンペアへの換算はできない。

最終ステップだけを指標板・番号付き区分ポスター・二条件の対比として残す。カードのばね移動やポスター内の図の再生、スワイプ切替は使わない。

<!-- cell-board -->
```toon
bento:
  title: 最終ステップの電子累計
  cards[1]:
    - id: electrons
      label: 外部回路を通った電子の累計
      body:
        checklist:
          sections[1]:
            - heading: 外部回路を通った電子の累計（パケット）
              items[3]{label,state}:
                隔膜なし  0 パケット,info
                不透過膜  2 パケット,info
                多孔質膜  80 パケット,info
      tone: accent
  columns: 1
```
<!-- /cell-board -->

<!-- cell-catalog -->
```toon
"card-board":
  title: 膜ごとの最終電子累計
  numbered: true
  layout: grid
  cards[3]:
    - id: 隔膜なし
      title: 隔膜なし
      lines[2]{text}:
        外部回路を通った電子の累計（パケット）  0 パケット
        計算ステップ 20
      badge: 最終
    - id: 不透過膜
      title: 不透過膜
      lines[2]{text}:
        外部回路を通った電子の累計（パケット）  2 パケット
        計算ステップ 20
      badge: 最終
    - id: 多孔質膜
      title: 多孔質膜
      lines[2]{text}:
        外部回路を通った電子の累計（パケット）  80 パケット
        計算ステップ 20
      badge: 最終
  columns: 3
  caption: 番号付き区分ポスター。カード内の図は動かさない。
  legend[3]{key,label,tone,mark}:
    none,隔膜なし,danger,×
    block,不透過,warning,■
    porous,多孔質,success,●
  groups[2]:
    - label: 外部回路を通らない／止まる
      ids[2]: 隔膜なし,不透過膜
    - label: 毎回増える
      ids[1]: 多孔質膜
```
<!-- /cell-catalog -->

<!-- cell-compare -->
```toon
compare:
  title: 膜なしと多孔質（最終ステップ）
  sides[2]:
    - label: 隔膜なし
      body:
        checklist:
          sections[1]:
            - heading: 隔膜なし
              items[1]{label,state}:
                外部回路を通った電子の累計  0 パケット,info
      tone: danger
      verdict: 移動なし
    - label: 多孔質膜
      body:
        checklist:
          sections[1]:
            - heading: 多孔質膜
              items[1]{label,state}:
                外部回路を通った電子の累計  80 パケット,info
      tone: success
      verdict: 移動あり
```
<!-- /cell-compare -->

## 再現手順

[連結物体](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/main/fluidlib/link_chain.py)の全23姿勢と[電池](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/main/fluidlib/daniell_cell.py)の初期値を含む21時点を使う。
どちらも1コマ180ミリ秒は表示用である。[歩行ガイド](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/main/docs/gait-center.md)では横軸に位相を使っている。

リポジトリ直下で次を実行すると表を再計算できる。

```sh
python -m scripts.timeline_guides
python -m unittest discover -s tests -p 'test_timeline_guides.py'
```

GIFと手動で切り替える図も更新する場合は、隣に [DRAgoWing](https://github.com/myon-bioinformatics/DRAgoWing/tree/20d7f11515c198ca9826f13eb6a6773da202de22) と [Portfolio](https://github.com/myon-bioinformatics/myon-bioinformatics.github.io/tree/070c69cc69bb7ad8aeb35f2475e7bae980b62c35/vendor/toon_format) を置き、既存の描画機能とTOONを使う。

```sh
PYTHONPATH=../DRAgoWing:../myon-bioinformatics.github.io/vendor python -m scripts.timeline_guides --publish
```

同じ原稿を別の場所で使う場合は、GIFの代わりに実際の観測点を描く Markdown＋TOON を出力できる。追加するのは既存の TOON 読み書き部品だけで、Pillow やブラウザは出力に要らない。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.timeline_guides --rich-markdown > exhibit.md
```

`exhibit.md` には、GIFの代わりに同じ表示領域へ載せるタイムライン図と GIF 対応コマ（`duration_ms` 付き）、観測表、同一時点の `bento`、番号付き区分の `card-board`、二条件の `compare` が残る。DRAgoWing は座標と点の順序を描き、ascii_artist は指定した状態をコマ・カード・対比にする。PSWB の RenderMarket は同じ原稿で表示する。表示から物理的な遷移を判定し直さない。連続曲線に解析式がある場合は、SSIS などの提供元で評価した標本と観測値を区別して渡す。

QueRyu を使う場合、管理するのは生成・検証ジョブの状態（開始、成功、失敗など）である。例えば生成した原稿のハッシュを結果に記録できるが、そのジョブの状態を電池や連結物体の状態に読み替えない。
