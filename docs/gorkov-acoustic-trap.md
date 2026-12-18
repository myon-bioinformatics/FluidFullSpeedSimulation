# 音響トラクタービームの離散受入（静止投影）

定在超音波の Gor'kov ポテンシャルを軸上で標本し、圧力ノード罠が極小で復元力を持つことを受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 波長 λ | 8.575000e-03 m |
| 罠 z/λ | 0.250000 |
| 罠での \|F\| | 1.289607e-22 N |
| 復元積 | -4.491267e-11 |
| 曲率 | 2.761435e-11 |

[計算コード](../fluidlib/gorkov_acoustic_trap_sim.py)

## 再現手順

[GIF不要の原稿](gorkov-acoustic-trap-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gorkov_acoustic_trap --rich-markdown > docs/gorkov-acoustic-trap-rich.md
python -m scripts.gorkov_acoustic_trap
python -m unittest discover -s tests -p 'test_gorkov_acoustic_trap.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
