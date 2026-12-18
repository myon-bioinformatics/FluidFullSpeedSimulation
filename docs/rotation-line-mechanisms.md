# 回転だけで直線を描く（静止投影）

Oldham・剪叉・Hoeken・Cardan の四機構を、同期ループではなく静止カードと端点コマで残す。
純数学の直径恒等式は Aoi、物理パラメータの閉形式は SciSeqInfSuites。

## 機構一覧

- **十字滑块联轴器** (`oldham`): Oldham coupling (cross-slider) — 中間盤が十字に滑る
- **剪叉伸缩机构** (`scissor`): Scissor lift / lazy tong — 高所作業台・昇降
- **霍肯直线机构** (`hoeken`): Hoeken straight-line linkage — 歩行機構の足先
- **卡丹圆线机构** (`cardan`): Cardan gear (hypocycloid R/2) — 数学命題は Aoi Cardan

## 端点の受け入れ（例: Cardan）

| 状態 | 転がり角 / rad | x / m | 直径ずれ / m |
|:---|---:|---:|---:|
| 左端 | 3.1416 | -1.0000 | 0.000e+00 |
| 右端 | 0.0000 | 1.0000 | 0.000e+00 |

円周標本の最大直径ずれ: `0.000e+00`（目標 `< 1e-12`）。

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/rotation_line_mechanisms_sim.py)

## 再現手順

[GIF不要の原稿](rotation-line-mechanisms-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.rotation_line_mechanisms --rich-markdown > docs/rotation-line-mechanisms-rich.md
python -m scripts.rotation_line_mechanisms
python -m unittest discover -s tests -p 'test_rotation_line_mechanisms.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
