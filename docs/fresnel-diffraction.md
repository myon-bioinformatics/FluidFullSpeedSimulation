# フレネル回折の離散強度（静止投影）

短い動画 [One spiral shapes road bends and light fringes](https://x.com/matheorems/status/2134241447981527490)
から、**静止で検査できる主張だけ**を取る。画面の強度は I = 1/2 |chord|²。第一峰の印刷は 1.37。
螺旋の端は Cornu 螺旋の眼。物理の強度閉形式は SSIS `fresnel_diffraction_reference`。
離散標本をその閉形式と比べ、強度曲線だけを静止で残す。螺旋は動かさない。

## 数値受け入れ

文書化した t 格子で (C(t), S(t)) を取り、弦の規則から標本強度を作る。SSIS の
`fresnel_knife_edge_intensity` と比べる。これは離散標本の照合であり、連続極限の証明ではない。
動画の 1.37 は表示ラベルであり、模型をその桁に合わせていない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 |標本 − 閉形式| | `< 1e-12` |
| 強度を受け入れ | true |
| 影の縁 I | 0.25 |
| 影の縁を受け入れ | true |
| 模型の第一峰 t | 1.217 |
| 模型の第一峰 I | 1.370442815 |
| 動画ラベル 1.37 | 1.37 |
| |峰 − 動画 1.37| | 4.428e-04 |
| 螺旋を動かしたか | false |
<!-- /errors -->

差は離散標本の丸めである。

## 計算条件

- t = −2, −1, 0, 0.5, 1.22, 2, 4, 8
- 強度の許容 1e-12
- 観測は既存格子点のみ
- 螺旋の再生はしない

### 四枚

- **01 螺旋**: C(t)+iS(t) = ∫_0^t exp(i π u² / 2) du / 極限は (1+i)/2。螺旋そのものは動かさない。
- **02 強度**: 画面の約束は I = 1/2 |chord|² / 弦は反対側の眼 (−1/2, −1/2) へ結ぶ。
- **03 影の縁**: 幾何学的な影の縁 t=0 では I=1/4 / 離散標本を SSIS 閉形式と比べる。
- **04 第一峰**: 照明側の最初の峰はおよそ 1.370 / 動画の印刷 1.37 は表示ラベルであり、模型をその桁に合わせていない。

[計算コード](../fluidlib/fresnel_diffraction_sim.py)

## 再現手順

[GIF不要の原稿](fresnel-diffraction-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.fresnel_diffraction --rich-markdown > docs/fresnel-diffraction-rich.md
python -m scripts.fresnel_diffraction
python -m unittest discover -s tests -p 'test_fresnel_diffraction.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
