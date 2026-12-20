# AFIR 模型の離散降下（静止投影）

短い動画 [人工の力で反応を探す](https://x.com/gijutsu_himitsu/status/2134487437699396013)
から、**静止で検査できる主張だけ**を取る。DFT は走らせない。SSIS
`afir_linear_bias_reference` の二重井戸に線形バイアスを足し、離散の勾配降下で傾いた障壁を下る。
力を外したあとの模型障壁も静止で残す。動画ラベル 0/96、67/96、2.1 eV、1.2 eV は
このシミュレーションの出力ではない。

## 数値受け入れ

臨界バイアスを超えると反応物 x=+1 から降下して x<0 へ進む。弱いバイアスでは反応物側に戻る。
バイアスを外すと模型障壁は B のまま。動画の eV とは別量である。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 臨界バイアス α | 1.53960071784 |
| 強い力で越えたか | true |
| 弱い力で戻ったか | true |
| 模型障壁 B | 1 |
| 走査上の無バイアス障壁 | 1 |
| 動画ラベル 0/96 | 0/96 |
| 動画ラベル 67/96 | 67/96 |
| 動画ラベル 2.1 eV | 2.1 |
| 動画ラベル 1.2 eV | 1.2 |
| DFT を走らせたか | false |
| 模型が動画 DFT を再現するか | false |
<!-- /errors -->

差は離散降下の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- 模型: E(x)=B(x²−1)²、B=1、F(x)=E(x)+αx
- 強いバイアス: α_crit + 0.1
- 弱いバイアス: 0.2
- 降下: η=0.05、80 歩
- 観測は既存格子点のみ

### 四枚

- **01 模型**: SSIS の二重井戸 E(x)=B(x²−1)² に線形バイアス αx を足す / DFT は走らせない。動画の eV は表示ラベル。
- **02 傾ける**: 人工の力は地形を傾けるのと同じ / α が臨界を超えると反応物側から下りられる。
- **03 降下**: 離散の勾配降下で傾いた障壁を下る / 弱いバイアスでは反応物側に戻る。
- **04 力を外す**: バイアスを外すと模型の峠 B が戻る / 2.1 eV と 1.2 eV は動画ラベルであり模型障壁ではない。

[計算コード](../fluidlib/afir_model_sim.py)

## 再現手順

[GIF不要の原稿](afir-model-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.afir_model --rich-markdown > docs/afir-model-rich.md
python -m scripts.afir_model
python -m unittest discover -s tests -p 'test_afir_model.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
