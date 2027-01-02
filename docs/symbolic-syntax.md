# The Symbolic Syntax（静止投影）

Matheorems の [The Symbolic Syntax](https://x.com/matheorems/status/2133667046760349793) リールから、
十の物理記号（L, g, H, γ, ε₀, W/Z, μ₀, u/d, k, Higgs）の**静止で検査できる主張だけ**を取る。
アニメーションエンジンや中割は置かない。

この原稿は段階を番号付きカードと手送りコマ、λ の断面と Higgs 曲線を `spatial`、
陽子/中性子の電荷と L/H を `compare` で残す。

## 数値受け入れ

閉形式の正本は SSIS `symbolic_syntax_reference`（光子の c は Maxwell 正本へ委譲）。
陽子 uud=+1・中性子 udd=0、格子点上の λk=2π、標本 (T,V) での L/H、
c≈299792458 m/s、Mexican-hat の VEV 残差を確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| カタログ記号数 | 10 |
| 陽子電荷誤差 \|Q_p−1\| | `< 1e-12` |
| 中性子電荷誤差 \|Q_n\| | `< 1e-12` |
| \|λk − 2π\| 最大 | `< 1e-12` |
| \|L − (T−V)\| 最大 | `< 1e-12` |
| \|H − (T+V)\| 最大 | `< 1e-12` |
| c = 1/√(μ₀ε₀) | 2.997925e+08 m/s |
| \|c − 299792458 m/s\| | 6.497e-06 m/s |
| Higgs VEV 残差 | `< 1e-12` |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。QCD の質量生成や動的対称性の破れは扱わない。

## 計算条件

- 既定波長: 4×10⁻⁷ m、8×10⁻⁷ m、3×10⁻² m（各 2λ を 64 分割、観測は既存格子点のみ）
- Higgs: μ²=1、λ=1 → VEV=1（V(φ)=−½μ²φ²+¼λφ⁴）
- エネルギー標本: (T,V) ∈ {(1,0),(0.5,0.5),(0,1),(2,1)}

### 十記号の段階

- **01 L**: L = T − V / ラグランジアンは運動とポテンシャルの差。
- **02 g**: グルーオン 8 色・質量 0・スピン 1 / 強い力のゲージ粒子。色の状態は 8。
- **03 H**: H = T + V / ハミルトニアンは運動とポテンシャルの和。
- **04 γ**: c = 1/√(μ₀ε₀) / 光子の速さは真空定数から出る（Maxwell 正本）。
- **05 ε₀**: ε₀ ≈ 8.85×10⁻¹² F/m / 真空の誘電率。μ₀ と組んで光速を決める。
- **06 W/Z**: m_W ≈ 80.4 GeV、m_Z ≈ 91.2 GeV / 弱い力のゲージボソン。質量はレール表記。
- **07 μ₀**: μ₀ ≈ 1.26×10⁻⁶ N/A² / 真空の透磁率。ε₀ と組んで光速を決める。
- **08 u/d**: 陽子 uud = +1、中性子 udd = 0 / クォーク電荷 2/3 と −1/3 の離散和。
- **09 k**: λ = 2π / k / 波数と波長は格子点上で互いに逆。
- **10 Higgs**: V(φ)=−½μ²φ²+¼λφ⁴、|φ|=√(μ²/λ) / Mexican-hat の真空期待値を静止曲線で残す。

[計算コード](../fluidlib/symbolic_syntax_sim.py)

## 再現手順

GIF不要の原稿は既存生成器から出力して Better than Word で開ける。Portfolio の TOON を隣に置く。
[生成済みの原本（固定時点）](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation/blob/3b9ade080d3052f65bacc8744fc13e3fbeb7f57b/docs/symbolic-syntax-rich.md) も参照できる。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.symbolic_syntax --rich-markdown > /tmp/symbolic-syntax-rich.md
python -m scripts.symbolic_syntax
python -m unittest discover -s tests -p 'test_symbolic_syntax.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
