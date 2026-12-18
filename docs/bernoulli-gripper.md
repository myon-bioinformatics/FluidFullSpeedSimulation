# Bernoulli グリッパ（静止投影）

ノズルから薄い隙間へ押し出した空気は放射状に流れ、$v_r=Q/(2\pi r h)$ となる。
Bernoulli で静圧が下がり、パッドは非接触で薄板を吸い上げる。
吸着力は $F=(\rho Q^2/(4\pi h^2))\ln(R/r_0)$（非粘性モデル）。

この原稿はアニメーションを再生しない。段階は番号付きカード、隙間対比はパネル、
外形は `spatial` の折れ線で残す。平行・磁気・針などの機械チャックは扱わない。

## 数値受け入れ

物理の閉じた式は SSIS `bernoulli_potential_flow_reference`。ここは受入と保存則。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 内縁 v_r | 318.309886 |
| 内縁 Δp | 62059.224981 |
| 吸着力 F | 62.756750 |
| Bernoulli ΔH | `< 1e-12` |
| 放射流路の保存 | True |
<!-- /errors -->

差は離散化・丸めの誤差であり、粘性境界層やコアンダの証明ではない。

## 計算条件

- 流量・内外半径・隙間の既定はシミュレーション関数の既定値
- 放射流路の整数パケットは供給 → 隙間 → 周囲で総量不変

[計算コード](../fluidlib/bernoulli_gripper_sim.py)

## 再現手順

[GIF不要の原稿](bernoulli-gripper-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.bernoulli_gripper --rich-markdown > docs/bernoulli-gripper-rich.md
python -m scripts.bernoulli_gripper
python -m unittest discover -s tests -p 'test_bernoulli_gripper.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
