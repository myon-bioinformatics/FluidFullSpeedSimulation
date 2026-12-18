# Rutherford 金箔散乱の離散受入（静止投影）

衝突径数格子から散乱角を求め、1/sin⁴(θ/2) の前方優勢を受け入れる。
閉形式は SciSeqInfSuites、数学命題は Aoi。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 前方比 | 9.748516e+03 |
| 直進数 | 15 |
| 後方数 | 11 |
| 前方優勢 | True |

[計算コード](../fluidlib/rutherford_scattering_sim.py)

## 再現手順

[GIF不要の原稿](rutherford-scattering-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rutherford_scattering --rich-markdown > docs/rutherford-scattering-rich.md
python -m scripts.rutherford_scattering
python -m unittest discover -s tests -p 'test_rutherford_scattering.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
