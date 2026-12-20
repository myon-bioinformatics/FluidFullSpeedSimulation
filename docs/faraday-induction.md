# ファラデー誘導の離散受入（静止投影）

短い動画 [Electromagnetic Induction](https://x.com/cosmosarcive/status/2134148468969025800)
から、**静止で検査できる主張だけ**を取る。六枚は磁束、Faraday、Lenz、動く棒、自己誘導、交流発電機。
場のソルバや相互インダクタンスの RK4（`mutual_inductance_sim`）は使わない。
アニメーションエンジンや中割は置かない。

表示値は θ=40° で Φ=0.76 BA、N=8、B=0.5 T、L=0.2 m、例 0.5×0.2×2.20=0.22 V、
ωt=72° で ε=0.95 ε_max。面積 A と角速度 ω は動画に印刷されないので模型値として置く。

## 数値受け入れ

閉形式の正本は SSIS `faraday_induction_reference`。磁束または発電機角を固定格子で標本し、
文書化した刻み dt の中心差分 dΦ/dt を解析起電力と比べる。静止磁石では起電力 0。
動く棒は離散 Δx/Δt を BLv と比べる。発電機標本は NBA ω sin(ωt) と比べる。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| θ=40° の Φ/(BA) | 0.766044 |
| |Φ/(BA) − 0.76| | 6.044e-03 |
| 静止磁石の ε | `< 1e-12` |
| 有限差分と閉形式の最大 |Δε| | 6.615e-06 |
| 発電機標本と NBA ω sin(ωt) | `< 1e-12` |
| 棒の |Δx/Δt − v| | `< 1e-12` |
| 棒の |ε − BLv| | `< 1e-12` |
| 例 0.5×0.2×2.20 | 0.22 V |
| ωt=72° の ε/ε_max | 0.951057 |
| |ε/ε_max − 0.95| | 1.057e-03 |
| 有限差分の許容 | 5.0e-05 V |
| 有限差分を受け入れ | true |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。表示 0.76 と 0.95 は丸め桁である。

## 計算条件

- 模型: B = 0.5 T、A = 0.04 m²、N = 8、ω = 2π rad/s
- 発電機格子: dt = 0.001 s、1000 歩。有限差分の許容 5e-5 V
- 動く棒: L = 0.2 m、v = 2.20 m/s、dt = 0.05 s、8 歩
- 自己誘導の A = 1e-4 m²、ℓ = 0.10 m は模型。μ₀ は Maxwell 真空の正本
- 観測は既存格子点のみ

### 六枚

- **01 磁束**: Φ = BA cos θ / θ=40° の表示は 0.76 BA。格子上で θ を標本する。
- **02 Faraday**: ε = −N dΦ/dt、N=8 / 有限差分の dΦ/dt を閉形式の起電力と比べる。
- **03 Lenz**: dΦ/dt > 0 なら ε < 0 / 符号はレンツ。静止磁石では ε=0。
- **04 動く棒**: ε = B L v、B=0.5 T、L=0.2 m / 離散 Δx/Δt を BLv と比べる。例は 2.20 m/s で 0.22 V。
- **05 自己誘導**: ε = −L dI/dt、L = μ₀ N² A / ℓ / μ₀ は Maxwell 真空の正本。
- **06 交流発電機**: ε = NBA ω sin(ωt) / ωt=72° の表示は 0.95 ε_max。

[計算コード](../fluidlib/faraday_induction_sim.py)

## 再現手順

[GIF不要の原稿](faraday-induction-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.faraday_induction --rich-markdown > docs/faraday-induction-rich.md
python -m scripts.faraday_induction
python -m unittest discover -s tests -p 'test_faraday_induction.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
