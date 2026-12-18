# Bernoulli と物体まわりの流れ（静止投影）

同じ流線上では $p + \tfrac12\rho v^2 + \rho g h$ が一定である。円柱のポテンシャル流では
表面速度 $|v|=2U|\sin\theta|$、圧力係数 $C_p=1-4\sin^2\theta$ となり、非循環では
抗力係数も揚力係数も 0（ダランベール）。循環 $\Gamma$ を入れると揚力は $\rho U\Gamma$。

この原稿はアニメーションを再生しない。段階は番号付きカード、円と翼型は対比パネル、
外形は `spatial` の折れ線で残す。

## 数値受け入れ

物理の閉じた式は SSIS `bernoulli_potential_flow_reference`。ここは受入と保存則。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| よどみ点 Cp | 1.000000 |
| 赤道 Cp | -3.000000 |
| Cd（非循環） | `< 1e-12` |
| Cl（非循環） | `< 1e-12` |
| Bernoulli ΔH | `< 1e-12` |
| バイパス保存 | True |
<!-- /errors -->

差は離散化・積分の誤差であり、粘性伴流の証明ではない。実在の円柱抗力はポテンシャルの外。

## 計算条件

- よどみ点・赤道の $C_p$ 目標: $1$ と $-3$
- 非循環の $C_d,C_l$ 目標: $0$
- カプセル・円・翼型のバイパスは同一トポロジの整数パケット

[計算コード](../fluidlib/bernoulli_bodies_sim.py)

## 再現手順

[GIF不要の原稿](bernoulli-bodies-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.bernoulli_bodies --rich-markdown > docs/bernoulli-bodies-rich.md
python -m scripts.bernoulli_bodies
python -m unittest discover -s tests -p 'test_bernoulli_bodies.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
