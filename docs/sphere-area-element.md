# 球面の面積要素（静止投影）

図 [Differential Area of a Sphere](https://x.com/mathemetica/status/2133830257669246995)
から、**静止で検査できる主張だけ**を取る。印刷パッチの辺は r dθ と r sin θ dφ、
dA = r² sin θ dθ dφ。述べた半径で面積要素を離散格子に足し、4 π r² へ近づくことを受け入れる。
これは幾何の静止であり、アニメーションではない。閉形式の正本は SSIS
`sphere_surface_element_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 述べた半径 | 1 |
| 離散面積 | 12.5703589329 |
| 閉形式 4πr² | 12.5663706144 |
| 相対誤差 | 3.174e-04 |
| 面積を受け入れ | true |
| アニメーションしたか | false |
<!-- /errors -->

差は中点格子の丸めであり、連続極限の証明ではない。

## 計算条件

- 半径 r = 1
- θ 分割 36、φ 分割 72
- 中点で SSIS `spherical_area_element` を足す
- 観測は既存格子点のみ

### 四枚

- **01 辺**: 極方向の辺は r dθ、方位方向の辺は r sin θ dφ / 印刷されたパッチの二辺。球は回さない。
- **02 面積要素**: dA = (r dθ)(r sin θ dφ) = r² sin θ dθ dφ / 閉形式の正本は SSIS sphere_surface_element_reference。
- **03 離散和**: 述べた半径で dA を (θ, φ) 格子に足す / 和は 4 π r² に近づく。連続極限の証明ではない。
- **04 表面積分**: 定数 f なら ∫∫ f dA = 4 π r² f / 印刷の積分表示はラベル。アニメーションはしない。

[計算コード](../fluidlib/sphere_area_element_sim.py)

## 再現手順

[GIF不要の原稿](sphere-area-element-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.sphere_area_element --rich-markdown > docs/sphere-area-element-rich.md
python -m scripts.sphere_area_element
python -m unittest discover -s tests -p 'test_sphere_area_element.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
