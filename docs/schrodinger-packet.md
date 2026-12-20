# 自由 Schrödinger 波束（静止投影）

動画 [Schrödinger's Equation](https://x.com/anish2good/status/2134203152065081700)
から、**静止で検査できる主張だけ**を取る。ħ=m=1。印刷の幅は
σ(t)=σ0 √(1+(t/(2 σ0²))²)。開始ラベルは 0.80、遅いコマは 1.38。x は -10.5 から 10.5。
離散標本でノルムが 1 付近に留まり、幅が増えることを受け入れる。ラベルは模型出力ではない。
Klein-Gordon 波束は使わない。3:2 ポリリズムはシミュレーション入力ではない。
閉形式の正本は SSIS `schrodinger_free_packet_reference`。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| ħ | 1 |
| m | 1 |
| 始めの離散ノルム | 1 |
| 遅い離散ノルム | 0.999999999337 |
| 始めの離散幅 | 0.8 |
| 遅い離散幅 | 1.69999997799 |
| ノルムが 1 付近か | true |
| 幅が増えたか | true |
| 動画ラベル σ 始め | 0.80 |
| 動画ラベル σ 終わり | 1.38 |
| ラベルを模型に合わせたか | false |
| ポリリズムを入力したか | false |
| Klein-Gordon を流用したか | false |
| アニメーションしたか | false |
<!-- /errors -->

差は有限窓の台形則の丸めである。動画ラベルは外部表示として残す。

## 計算条件

- ħ = m = 1、σ0 は開始ラベル 0.80
- x ∈ [-10.5, 10.5]、211 点
- 遅い時刻 t = 2.4（ラベル 1.38 に合わせない）
- 観測は既存格子点のみ

### 四枚

- **01 方程式**: iħ ∂Ψ/∂t = -(ħ²/2m) ∂²Ψ/∂x² / 自由粒子。Klein-Gordon とは別の分散。
- **02 確率密度**: ρ(x,t)=|Ψ|²、∫ρ dx = 1 / 位相は回る。全確率は 1 のまま。
- **03 広がり**: σ(t)=σ0 √(1+(t/(2 σ0²))²)、ħ=m=1 / 開始ラベル 0.80、遅いコマのラベル 1.38。模型をその桁に合わせない。
- **04 窓**: x は -10.5 から 10.5 / 3:2 ポリリズムは表示であり、シミュレーション入力ではない。

[計算コード](../fluidlib/schrodinger_packet_sim.py)

## 再現手順

[GIF不要の原稿](schrodinger-packet-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.schrodinger_packet --rich-markdown > docs/schrodinger-packet-rich.md
python -m scripts.schrodinger_packet
python -m unittest discover -s tests -p 'test_schrodinger_packet.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
