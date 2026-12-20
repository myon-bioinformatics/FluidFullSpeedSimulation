# 黄金螺旋（静止投影）

r(θ) = a exp(k θ)、k = 2 ln(φ)/π。四分の一回転で半径が φ 倍になることを
離散標本で受け入れる。これは幾何であり、エネルギー保存ではない。黄金螺旋は
回転抵抗の減衰を止めない。閉形式の正本は SSIS `golden_spiral_geometry_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた a | 1 |
| φ | 1.61803398875 |
| k | 0.30634896253 |
| 四分の一回転比の最大誤差 | `< 1e-12` |
| 四分の一回転を受け入れ | true |
| 幾何か | true |
| 減衰則か | false |
| 黄金回転がエネルギーを保存するか | false |
| 回転抵抗の減衰を止めるか | false |
| アニメーションしたか | false |
<!-- /errors -->

差は閉形式標本の丸めであり、減衰の模型ではない。

## 計算条件

- a = 1
- θ ∈ [0, 2π]、17 点
- 観測は既存格子点と四分の一回転の対のみ

### 四枚

- **01 閉形式**: r(θ) = a exp(k θ)、k = 2 ln(φ)/π / φ = (1+√5)/2。これは幾何であり減衰則ではない。
- **02 四分の一回転**: Δθ = π/2 で半径は φ 倍 / 離散標本でその比を受け入れる。
- **03 標本**: 述べた a と θ 格子で SSIS 閉形式を標本する / 螺旋は動かさない。
- **04 減衰ではない**: 黄金比の自己相似性はエネルギー保存ではない / 回転抵抗の減衰を止める、とは言わない。

[計算コード](../fluidlib/golden_spiral_sim.py)

## 再現手順

[GIF不要の原稿](golden-spiral-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.golden_spiral --rich-markdown > docs/golden-spiral-rich.md
python -m scripts.golden_spiral
python -m unittest discover -s tests -p 'test_golden_spiral.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
