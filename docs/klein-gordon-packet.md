# Klein-Gordon 波束（静止投影）

相対論的自由場の分散関係 ω² = c²k² + (mc²/ℏ)² では、位相速度 v_p = ω/k と
群速度 v_g = c²k/ω が v_p·v_g = c² を満たす。質量ありの波束は広がり、
質量なしは光円錐上で形が保たれる（[@matheorems の例](https://x.com/matheorems/status/2133697245862088904)）。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマ、
強度断面は `spatial` の折れ線で残す。

## 数値受け入れ

物理の閉じた式は SSIS `klein_gordon_reference`。数学命題は Aoi。
FFSS はスペクトル位相進化の離散受入と静止投影のみ。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| ツイート例 v_g/c | 0.707107 |
| ツイート例 v_p/c | 1.414214 |
| |v_p·v_g − c²|（m>0） | `< 1e-12` |
| |⟨v⟩ − v_g|（m>0） | 1.070e-02 |
| |⟨v⟩ − v_g|（m=0） | 1.191e-05 |
| 幅の増加（m>0） | 4.426e-02 |
| 幅の増加（m=0） | 3.239e-05 |
<!-- /errors -->

差は離散格子の丸めであり、連続極限の証明ではない。フル PDE ソルバは置かない。

## 計算条件

- 自然単位 c = ℏ = 1
- m>0: k₀ = μ = m c / ℏ（ツイート例）、σ_k = 0.2、t ∈ [0, 10]
- m=0: k₀ = 1、同じ格子
- 観測は既存 (x, t) 格子点のみ

### 導出の段階

- **01 分散関係**: ω² = c² k² + (m c² / ℏ)² / 閉形式の正本は SSIS klein_gordon_reference。
- **02 位相速度**: v_p = ω / k / 質量ありでは |v_p| > c になり得る（超光速情報ではない）。
- **03 群速度**: v_g = dω/dk = c² k / ω / 包絡の重心はこの速さで動く。
- **04 積の恒等式**: v_p · v_g = c² / ツイート例では ≈0.71c と ≈1.41c（積は c²）。
- **05 分散の有無**: m=0 は光円錐・形が保たれる / m>0 は広がる / 離散受入はスペクトル位相進化のみ（PDE ソルバなし）。

[計算コード](../fluidlib/klein_gordon_packet_sim.py)

## 再現手順

[GIF不要の原稿](klein-gordon-packet-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.klein_gordon_packet --rich-markdown > docs/klein-gordon-packet-rich.md
python -m scripts.klein_gordon_packet
python -m unittest discover -s tests -p 'test_klein_gordon_packet.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
