# ガンマ関数の離散求積（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の求積と静止投影だけを置く。
> Aoi `main` にガンマ関数の命題フォルダはまだ無い。名前だけの再利用はしない。
> SSIS に Gamma モジュールは置かない。

短い動画 [Gamma](https://x.com/mathemetica/status/2134091357312709026)
から、**静止で検査できる主張だけ**を取る。∫ t^(z−1) e^(−t) dt をいくつかの正の実数 z で求積し、
`math.gamma` と比べる。Γ(n+1)=n! と Γ(1/2)≈√π を記録する。|Γ| の 3D アニメーションは置かない。

## 数値受け入れ

t = u² と置いて Γ(z) = 2 ∫_0^∞ u^(2z−1) e^(−u²) du とし、文書化した区間と分割の複合 Simpson で求積する。
これはオイラー積分の離散評価であり、連続極限の証明ではない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 最大 |求積 − math.gamma| | `< 1e-12` |
| 求積を受け入れ | true |
| 求積の Γ(1/2) | 1.77245385091 |
| √π | 1.77245385091 |
| |求積 Γ(1/2) − √π| | `< 1e-12` |
| |math.gamma(1/2) − √π| | `< 1e-12` |
| 最大 |Γ(n+1) − n!| | `< 1e-12` |
| 最大 |求積(n+1) − n!| | 1.833e-12 |
| 階乗を受け入れ | true |
| 求積の許容 | 1.0e-10 |
| z=0.5 の求積 | 1.77245385091 |
| z=1.5 の求積 | 0.886226925453 |
| z=2.5 の求積 | 1.32934038818 |
| z=3.7 の求積 | 4.1706517838 |
<!-- /errors -->

### 静止表

| z | 求積 |
|:---|---:|
| 0.5 | 1.77245385091 |
| 1.5 | 0.886226925453 |
| 2.5 | 1.32934038818 |
| 3.7 | 4.1706517838 |

差は離散求積の丸めである。

## 計算条件

- z = 0.5, 1.5, 2.5, 3.7
- u の上限 8、分割 20000（偶数）
- 求積の許容 1e-10
- 階乗は n=1..5
- 観測は既存格子点のみ

### 四枚

- **01 積分**: Γ(z) = ∫_0^∞ t^(z−1) e^(−t) dt （z>0） / 数学の定義は Aoi。ここは離散求積だけ。
- **02 求積**: t = u² のあと複合 Simpson / 文書化した分割数で math.gamma と比べる。
- **03 半整数**: Γ(1/2) ≈ √π / 求積値と math.gamma(0.5) を同じ表に残す。
- **04 階乗**: Γ(n+1) = n! / n=1..5 を記録する。

[計算コード](../fluidlib/gamma_quadrature_sim.py)

## 再現手順

[GIF不要の原稿](gamma-quadrature-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.gamma_quadrature --rich-markdown > docs/gamma-quadrature-rich.md
python -m scripts.gamma_quadrature
python -m unittest discover -s tests -p 'test_gamma_quadrature.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
