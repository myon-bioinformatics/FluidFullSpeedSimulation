# ばね鉢・円盤ラグランジュの離散受入（静止投影）

L = T − V の 2 自由度を RK4 で積分し、エネルギー保存と小振動モーダルを受け入れる。
閉形式は SciSeqInfSuites、作用の停留は Aoi。周波数は微小振幅の線形解析参照で、非線形軌道から計測した値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| max \|ΔE\| | 1.998401e-15 J |
| 線形解析参照 ω_x | 8.164966 rad/s |
| 線形解析参照 ω_φ | 8.082904 rad/s |
| モーダル \|Δx\| | 3.540446e-05 m |
| モーダル \|Δφ\| | 1.975529e-03 rad |

[計算コード](../fluidlib/lagrangian_disk_bowl_sim.py)

## 再現手順

[GIF不要の原稿](lagrangian-disk-bowl-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lagrangian_disk_bowl --rich-markdown > docs/lagrangian-disk-bowl-rich.md
python -m scripts.lagrangian_disk_bowl
python -m unittest discover -s tests -p 'test_lagrangian_disk_bowl.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
