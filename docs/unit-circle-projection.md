# 単位円と sin / cos の分離（静止投影）

単位円上の点 (cos θ, sin θ) を、円そのものと、横方向のコサイン・高さ方向のサインに
独立して描き分ける。θ を第 3 軸に伸ばすと螺旋になり、床と壁への影がそれぞれ cos / sin。

数学恒等式の正本は [Aoi `research/euler-formula`](https://github.com/myon-bioinformatics/Aoi/tree/main/research/euler-formula)（E1–E5）。
物理閉形式は置かない。FFSS は離散標本の受入と静止投影、および 3D 用 DRAgoWing 図形記録。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| \|cos²+sin² − 1\| max | `< 1e-12` |
| ランドマーク誤差 | `< 1e-12` |
| 螺旋 xy と独立系列の差 | `< 1e-12` |
| 標本数 | 128 |
| 周回数 | 2.0 |
<!-- /errors -->

差は浮動小数の丸めであり、連続極限の証明ではない。再生ループや自作 WebGL は置かない。

## 計算条件

- 半径 1（※半径を1としたとき）
- θ ∈ [0, 4π] rad（既定 2 周）、標本 128
- 観測は既存 θ 格子点のみ

### 導出の段階

- **01 単位円**: 半径 1 の円上の点 (cos θ, sin θ) / ※半径を1としたとき。
- **02 コサイン = 横**: x(θ) = cos θ を θ 軸に独立描画 / 床面への影（横方向）。
- **03 サイン = 高さ**: y(θ) = sin θ を θ 軸に独立描画 / 壁面への影（高さ方向）。
- **04 3D タイムライン**: 螺旋 (cos θ, sin θ, θ) / 描画は DRAgoWing の spatial_figure（自作 3D エンジンは置かない）。

[計算コード](../fluidlib/unit_circle_projection_sim.py)

## 3D タイムライン（DRAgoWing spatial）

自作の 3D タイムラインエンジンは置かない。図形は [DRAgoWing の `spatial_figure`](https://github.com/myon-bioinformatics/DRAgoWing#3d-空間図で複数の軌跡を同時に追う)
の引数（`dims=3`、名前・色・太さ付き polyline、箱の比 x:y:z = 1:1:1.6）として出し、描画は DRAgoWing に任せる。

```sh
# DRAgoWing 側で figure_fence_spec(記録) → Plotly ホストへ
python -m scripts.unit_circle_projection --spatial-json
```

生成物: [unit-circle-projection-spatial.json](unit-circle-projection-spatial.json)

## 再現手順

[GIF不要の原稿](unit-circle-projection-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.unit_circle_projection --rich-markdown > docs/unit-circle-projection-rich.md
python -m scripts.unit_circle_projection
python -m unittest discover -s tests -p 'test_unit_circle_projection.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
