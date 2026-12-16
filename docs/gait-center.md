# 歩行姿勢と重心の位置

位相が中央に達したとき、重心が最も前に出るのは**全力走**、最も高くなるのは**行進**である。

![歩行・行進・全力走の半周期を同じ縮尺で比較。緑は支持足、赤は重心、点線は鉛直投影。](gait-center.gif)

緑の点が支持足、赤い点が重心である。赤い点線を下にたどると、支持足からの水平差が読める。正は前方、負は後方を示す。

## 位相 0.500 の比較

表は全41フレームのうち **21枚目** の値で固定している。距離はすべてモデル単位である。

<!-- middle -->
| 姿勢 | 水平差 | 重心の高さ |
|:---|---:|---:|
| 歩行 | +0.215 | 1.089 |
| 行進 | +0.032 | 1.254 |
| 全力走 | +0.471 | 0.750 |
<!-- /middle -->

## 行進の開始時に注目

行進の重心は最初の1コマで約0.099下がる。位相0だけ遊脚の高さに特別な値を使うためである。この段差は計算式に由来する。

<!-- start -->
| 位相 | 水平差 | 重心の高さ |
|:---|---:|---:|
| 0.000 | -0.226 | 1.228 |
| 0.025 | -0.136 | 1.128 |
| 0.050 | -0.131 | 1.143 |
<!-- /start -->

## 計算条件

左右の大腿と下腿は各1、胴体は0.6。5本の棒の線密度を等しいと仮定し、各棒の中点を長さで加重平均して重心を求めた。表示値はその位置から支持足の座標を引いたものである。

このモデルは腕や頭の質量を含まない。重心の位置だけで転倒の有無は判断できない。

[FFSS の計算式と使用した版](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/cadcb6ef5dfbfda8fff868cb7263dcc3a08cb0bb/fluidlib/foot_gait.py)

## 再現手順

[GIF不要の原稿](gait-center-rich.md) を Better than Word で開くと、水平差と高さを位相ごとに比較できる。行進の最初の段差を見分けるため、点の間は補間しない。

[Portfolio の TOON](https://github.com/myon-bioinformatics/myon-bioinformatics.github.io/tree/070c69cc69bb7ad8aeb35f2475e7bae980b62c35/vendor/toon_format) を使って原稿を再生成する。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gait_center --rich-markdown > docs/gait-center-rich.md
```


[README](../README.md) とこの原稿は同じ [GIF](gait-center.gif) を参照する。
リポジトリ直下で次を実行すると、[歩行モデル](../fluidlib/foot_gait.py) の出力から表を更新できる。

```sh
python -m scripts.gait_center
python -m unittest discover -s tests -p 'test_gait_center_report.py'
```

GIFの描画は [DRAgoWing](https://github.com/myon-bioinformatics/DRAgoWing/blob/20d7f11515c198ca9826f13eb6a6773da202de22/draglib/gait.py) が担当する。GIFも作り直す場合のみ、隣に同リポジトリを置き、Pillow と日本語フォントを使う。掲載版は Pillow 13.0.0 と Noto Sans CJK で生成した。環境に合わせてフォントのパスを指定する。

```sh
PYTHONPATH=../DRAgoWing python -m scripts.gait_center --font /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc
```

[生成スクリプト](../scripts/gait_center.py) は各姿勢の同じ位相を並べる。1コマ90ミリ秒は表示間隔であり、歩行に要する実時間は設定していない。

[停止や折り返し、電池の状態変化を読む](timeline-guides.md)
