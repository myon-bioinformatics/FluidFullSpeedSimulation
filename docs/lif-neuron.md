# 漏れ積分発火の離散受入（静止投影）

生体ニューロンの LIF を前進オイラーで離散化し、発火回数と膜電位標本を受け入れる。
シグモイド恒等式は Aoi、膜電位の閉形式は SciSeqInfSuites。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 終了スパイク数 | 1 |
| V_∞ = V_r + R I | -5.000000e-02 V |
| 最終 V | -5.653999e-02 V |

[計算コード](../fluidlib/lif_neuron_sim.py)

## 再現手順

[GIF不要の原稿](lif-neuron-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lif_neuron --rich-markdown > docs/lif-neuron-rich.md
python -m scripts.lif_neuron
python -m unittest discover -s tests -p 'test_lif_neuron.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
