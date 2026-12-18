# 四つの濃度の式（粒子保存の静止投影）

モル濃度・質量モル濃度・モル分率・質量パーセントを、溶質/溶媒の粒子数と質量の保存で受け入れる。
定義の代数は Aoi、密度を介した換算は SciSeqInfSuites。

## 標本

| 状態 | 粒子合計 | M | m | x | mass% |
|:---|---:|---:|---:|---:|---:|
| 薄い | 100 | 2.0000 | 2.0000 | 0.0200 | 5.5267 |
| 濃い | 100 | 20.0000 | 20.0000 | 0.2000 | 36.9085 |

[計算コード](../fluidlib/concentration_particles_sim.py)

## 再現手順

[GIF不要の原稿](concentration-formulas-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.concentration_formulas --rich-markdown > docs/concentration-formulas-rich.md
python -m scripts.concentration_formulas
python -m unittest discover -s tests -p 'test_concentration_formulas.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
