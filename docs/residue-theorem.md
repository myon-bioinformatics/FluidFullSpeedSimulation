# 留数定理のつくりかた（静止投影）

> **数学命題の正本は [Aoi `research/residue-theorem`](https://github.com/myon-bioinformatics/Aoi/tree/main/research/residue-theorem)。** FFSS では数学を拡げない（静止投影の名残のみ）。

複素関数を実部と虚部に分け、全微分が複素掛け算になることを要求するとコーシー・リーマン方程式が出る。
内部が正則なら閉路積分は 0（コーシーの積分定理）。孤立特異点を入れるとローラン係数 c₋₁ だけが残り、それが留数である。内部の留数を足すと留数定理になる。

この原稿はアニメーションを再生しない。段階は番号付きカード、積分値は手送りコマ、閉路は `spatial` の折れ線で残す。

## 数値受け入れ

単位円（正の向き）上で角度中点則の円周積分を取る。標本数は 512。
複数極の積分は節点を極の側へ寄せる（円板の自己同型 u=(w+b)/(1+b̄w)、b は 0 と極の双曲中点）。積分そのものは数値の中点和のままで、固定中点則の値も並べて残す。既定の極では b=0 が最良なので固定則と同じ値になる。極が閉路に近い（|a|=0.99 など）ときは標本数を収束率から上限つきで選ぶ（`contour_samples=None`）。

<!-- poles -->
a1=(+0.25+0.00i), Res=1, a2=(-0.30+0.20i), Res=1, a3=(+0.10-0.35i), Res=2
<!-- /poles -->

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 正則 z² の |∫| | `< 1e-12` |
| 1/z の |∫ − 2πi| | `< 1e-12` |
| 複数極の |∫ − 2πi Σ Res| | `< 1e-12` |
| ローラン n≠−1 の最大誤差 | `< 1e-12` |
| ローラン n=−1 の誤差 | `< 1e-12` |
| コーシー・リーマン残差 (z²) | 0.000e+00 |
<!-- /errors -->

差は離散化誤差であり、連続極限の証明ではない。極が閉路の外にある場合や、非孤立特異点は扱わない。

## 計算条件

- 正則例: f(z)=z²（コーシー・リーマン残差は解析ヤコビアンで 0）
- 単極: f(z)=1/z → 目標 2πi
- 複数極: f(z)=Σ Res_k/(z−a_k) → 目標 2πi Σ Res_k
- ローラン: ∮ zⁿ dz は n=−1 のときだけ 2πi、それ以外は 0

[計算コード](../fluidlib/residue_theorem_sim.py)

## 再現手順

[GIF不要の原稿](residue-theorem-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.residue_theorem --rich-markdown > docs/residue-theorem-rich.md
python -m scripts.residue_theorem
python -m unittest discover -s tests -p 'test_residue_theorem.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
