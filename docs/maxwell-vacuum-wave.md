# 光速は電磁気から出る（静止投影）

真空では変化する B が E を巻き（Faraday）、変化する E が B を巻く（Ampère–Maxwell）。
片方の回転に他方を代入し ∇·E = 0 を使うと、電場は波動方程式
∇²E = μ₀ε₀ ∂²E/∂t² に従う。波の速さは c = 1/√(μ₀ε₀) であり、波長によらない。

この原稿はアニメーションを再生しない。段階は番号付きカードと手送りコマ、
E/B の断面は `spatial` の折れ線で残す。

## 数値受け入れ

教科書どおりの歴史的 SI 対（μ₀ = 4π×10⁻⁷、ε₀ = 8.854187817e-12）で
c = 1/√(μ₀ε₀) ≈ 2.997925e+08 m/s を取る。複数波長の平面波標本で位相速度と
|E|/|B| = c、E と B の同位相を確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| c = 1/√(μ₀ε₀) | 2.997925e+08 m/s |
| 位相速度の |v−c| 最大 | `< 1e-12` |
| |E/B − c|/c 最大 | `< 1e-12` |
| |E − cB| 最大（同位相） | `< 1e-12` |
| 波長数 | 3 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。媒質中の分散や導波路は扱わない。

## 計算条件

- μ₀ = 1.2566370614359173e-06、ε₀ = 8.854187817e-12
- 既定波長: 4×10⁻⁷ m、8×10⁻⁷ m、3×10⁻² m
- 各波長で経路長 2λ を 64 分割し、観測は既存格子点のみ

### 導出の段階

- **01 Faraday**: ∇×E = −∂B/∂t / 変わるする B は E を巻く（ファラデーの法則）。
- **02 Ampère–Maxwell**: ∇×B = μ₀ε₀ ∂E/∂t（真空・電流なし） / 変化する E は B を巻く。変位電流が閉じた系を作る。
- **03 回転を取る**: ∇×(∇×E) に Faraday と Ampère–Maxwell を代入 / ∇·E = 0（電荷なし）を使い、∇²E = μ₀ε₀ ∂²E/∂t² を得る。
- **04 波動方程式**: ∇²E⃗ = μ₀ε₀ ∂²E⃗/∂t² / 真空中の電場は波として伝わる。磁場も同じ速度。
- **05 光速**: c = 1/√(μ₀ε₀) ≈ 3.00×10⁸ m/s / 波長によらず位相速度は c。E と B は同位相・直交。

[計算コード](../fluidlib/maxwell_vacuum_wave_sim.py)

## 再現手順

[GIF不要の原稿](maxwell-vacuum-wave-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.maxwell_vacuum_wave --rich-markdown > docs/maxwell-vacuum-wave-rich.md
python -m scripts.maxwell_vacuum_wave
python -m unittest discover -s tests -p 'test_maxwell_vacuum_wave.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
