# Einstein の予測（静止投影）

Einstein の方程式は 6 つの奇妙な帰結を予言し、うち 4 つが観測された。
固有時間 $d\tau = dt\sqrt{1-v^2/c^2}$、Schwarzschild 影は地平線の約 2.6 倍
（厳密には $\sqrt{27}/2$）。白ホールとワームホールは解として妥当だが未観測。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマで残す。

## 数値受け入れ

物理の閉じた式は SSIS `einstein_gr_reference`。数学命題は Aoi `research/einstein-predictions`。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 影/地平線比 √27/2 | 2.598076 |
| 影比の誤差 | `< 1e-12` |
| Lorentz 因子の最大誤差 | `< 1e-12` |
| 確認済 | 4 |
| 未確認 | 2 |
<!-- /errors -->

差は浮動小数の丸めであり、場の方程式の数値解ではない。

## 計算条件

- β 標本: 0, 0.3, 0.6, 0.9
- 影/地平線比目標: $\sqrt{27}/2$

[計算コード](../fluidlib/einstein_predictions_sim.py)

## 再現手順

[GIF不要の原稿](einstein-predictions-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.einstein_predictions --rich-markdown > docs/einstein-predictions-rich.md
python -m scripts.einstein_predictions
python -m unittest discover -s tests -p 'test_einstein_predictions.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
