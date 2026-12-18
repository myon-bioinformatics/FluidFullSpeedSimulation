# 剛体 6DOF（並進 | 回転 | 合成・静止投影）

空間を動く剛体は独立な動き方がちょうど 6 つある。本体軸の並進
（surge / sway / heave）と、同じ軸まわりの回転（roll / pitch / yaw）。
三パネルは Translation、Rotation、Translation+Rotation を同期した静止図で並べる。

数学命題（DOF・SO(3)/SE(3)）の正本は Aoi。Euler 方程式・運動エネルギー・角速度写像の
閉形式は SciSeqInfSuites。FFSS は離散標本の受入と静止投影、および 3D 用 Plotly 図形 JSON。

着想: [@mathemetica 6DOF](https://x.com/mathemetica/status/2133888977421910273)。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| max |RᵀR−I|, |det R − 1| | `< 1e-12` |
| mode mask 誤差 | `< 1e-12` |
| 離散合成残差 | `< 1e-12` |
| 標本数 | 5 |
| DOF | 6 |
<!-- /errors -->

差は浮動小数の丸めであり、連続極限の証明ではない。再生ループや自作 WebGL は置かない。

## 計算条件

- 6 パラメータ: surge, sway, heave, roll, pitch, yaw（本体フレーム）
- 姿勢: R = Rz(yaw) Ry(pitch) Rx(roll)、離散左合成でも SO(3) 残差を受入
- モード: translation（R=I）/ rotation（p=0）/ combined
- 観測は既存の手送り格子点のみ（既定 5 点）

### 導出の段階

- **01 並進 3DOF**: surge / sway / heave — 本体軸の直線矢印 / 位置 3 数。向きは固定（R = I）。
- **02 回転 3DOF**: roll / pitch / yaw — 本体軸まわりの弧 / 姿勢 3 角。位置は原点固定。
- **03 合成 6DOF**: Translation + Rotation = 6 独立パラメータ / 離散合成でも RᵀR ≈ I・det R ≈ 1 を受入。
- **04 3D 静止図**: 飛行機シルエットの三パネル / 描画は MAKIMONO 登録の plotly（自作 3D エンジンは置かない）。

[計算コード](../fluidlib/rigid_body_6dof_sim.py)

## 3D 三パネル（巻物 plotly）

自作の 3D タイムラインエンジンは置かない。図形は Plotly schema の `scatter3d` で出し、
[MAKIMONO の登録モジュール `plotly`](https://github.com/myon-bioinformatics/MAKIMONO/blob/main/docs/browser-modules.md) に渡す。

```sh
# MAKIMONO 側で plotly を build したうえで newPlot(root, data, layout)
python -m scripts.rigid_body_6dof --plotly-json
```

生成物: [rigid-body-6dof-plotly.json](rigid-body-6dof-plotly.json)

## 再現手順

[GIF不要の原稿](rigid-body-6dof-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rigid_body_6dof --rich-markdown > docs/rigid-body-6dof-rich.md
python -m scripts.rigid_body_6dof
python -m unittest discover -s tests -p 'test_rigid_body_6dof.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
