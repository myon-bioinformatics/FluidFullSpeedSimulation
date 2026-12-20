# 回転抵抗（静止投影）

I dω/dt = -b ω を離散積分する。b = 0 では ω とエネルギーが述べた許容内で一定、
b > 0 ではエネルギーが減り、離散エネルギーは E0 exp(-2 (b/I) t) に近い。
強い風をゼロ抵抗とはしない。黄金螺旋が減衰を止めるとは言わない。
閉形式の正本は SSIS `rigid_rotor_linear_drag_reference`。
駆動減衰振動子・スピン歳差・回転直線機構は別模型。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 真空の b | 0 |
| 真空の終わりの ω | 10 |
| 真空の終わりの E | 50 |
| 真空で ω と E が一定か | true |
| 正の抵抗の b | 0.2 |
| 正の抵抗の終わりの E | 10.0948258997 |
| 正の抵抗で E が減ったか | true |
| 正の抵抗の E 相対誤差 | 4.553e-15 |
| 閉形式に近いか | true |
| 強い風を真空としたか | false |
| 黄金螺旋が減衰を止めるか | false |
| アニメーションしたか | false |
<!-- /errors -->

差は RK4 の丸めであり、連続極限の証明ではない。

## 計算条件

- I = 1、ω0 = 10、t ∈ [0, 4]
- 真空は b = 0、正の抵抗は b = 0.2
- 強い風の対照は b = 1（真空ではない）
- 観測は既存格子点のみ

### 四枚

- **01 方程式**: I dω/dt = -b ω / 線形の回転抵抗。駆動振動子・スピン歳差・回転直線機構とは別。
- **02 真空**: b = 0 なら ω とエネルギーは一定 / 述べた許容内で受け入れる。
- **03 正の抵抗**: b > 0 ならエネルギーは減る / 離散エネルギーは E0 exp(-2 (b/I) t) に近い。
- **04 非主張**: 強い風は真空極限ではない / 黄金螺旋は減衰を止めない。

[計算コード](../fluidlib/rotational_drag_sim.py)

## 再現手順

[GIF不要の原稿](rotational-drag-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotational_drag --rich-markdown > docs/rotational-drag-rich.md
python -m scripts.rotational_drag
python -m unittest discover -s tests -p 'test_rotational_drag.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
