# 歯車五節リンクの離散姿勢（静止投影）

等歯車 1:1 の五節機構で、歯ずれ位相ごとのペン軌跡幅を受け入れる。
閉形式は SciSeqInfSuites、位相代数は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| max\|x\|（0歯） | 2.530419e-16 m |
| max\|x\|（N/2） | 5.885891e-01 m |
| 直線の方が細い | True |

[計算コード](../fluidlib/geared_five_bar_sim.py)

## 再現手順

[GIF不要の原稿](geared-five-bar-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.geared_five_bar --rich-markdown > docs/geared-five-bar-rich.md
python -m scripts.geared_five_bar
python -m unittest discover -s tests -p 'test_geared_five_bar.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
