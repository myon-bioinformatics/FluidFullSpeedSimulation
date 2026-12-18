# テールゲート後流抗力の離散受入（静止投影）

荷台ゲート上げ/下げの粗い後流欠損を格子上で積分し、相対 ΔCd が正であることと SSIS の 2D/3D 帯を受け入れる。
格子結果は符号の受入用で、SciSeqInfSuites の 2D 閉形式や有限幅補正 3D と数値的に同等だとは扱わない。いずれも実車測定値ではない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| Cd（上げ） | 0.280463 |
| Cd（下げ） | 0.454736 |
| 格子の相対 ΔCd（符号確認） | 0.621377 |
| SSIS 2D 閉形式の相対 ΔCd | 0.403509 |
| SSIS 有限幅補正 3D の相対 ΔCd | 0.073718 |

[計算コード](../fluidlib/pickup_bed_drag_sim.py)

## 再現手順

[GIF不要の原稿](pickup-bed-drag-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.pickup_bed_drag --rich-markdown > docs/pickup-bed-drag-rich.md
python -m scripts.pickup_bed_drag
python -m unittest discover -s tests -p 'test_pickup_bed_drag.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
