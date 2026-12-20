# ヤコビアン・ヘッセ・Newton（静止投影）

> **数学命題の正本は Aoi。** FFSS では数学を拡げない。離散の残差と静止投影だけを置く。
> Aoi `main` の `research/vector-derivatives` と `research/calculus-topics` は曲線座標と微積分の族を扱うが、
> この鉢・`H_f = J_∇f`・Newton の命題フォルダはまだ無い。名前だけの再利用はしない。

二本の短い動画から、**静止で検査できる主張だけ**を取る。
[Jacobian vs Hessian](https://x.com/codek_tv/status/2134125322476077114) と
[The Hessian is just the Jacobian of the gradient](https://x.com/matheorems/status/2134314486756728968)。
アニメーションエンジンや中割は置かない。

鉢は f(x,y)=x⁴/24 + x² − 2xy + (5/2)y²。勾配は等高線に直交する。
ヘッセは勾配のヤコビアンと同じ 2×2 である。キャプションは Newton が 3 歩で底へ着くと言うが、
動画は座標を印刷しない。模型の始点は動画の測定ではない。

ヤコビアン対ヘッセの動画は、ある一点で
H_f(p)=J_∇f(p)=[[0.11, 0.15],[0.15, 0.15]] と鞍点の固有値 −0.03・0.28 を印刷する。
印刷 det J = 0.40 と有限の A'/A = 0.45 は近いが、同じ量としては定義しない。

## 数値受け入れ

文書化した点 (1.2, 0.5) で、勾配の刻み 1e-6、ヘッセの刻み 1e-4 の中心差分を解析微分と比べる。
同じ点で H と J_∇f が許容内で一致することを見る。物理の閉形式も SSIS モジュールも置かない。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 有限差分勾配の最大誤差 | 1.113e-10 |
| 有限差分ヘッセの最大誤差 | 1.920e-08 |
| |H − J_∇f| 最大 | 3.215e-10 |
| Newton 3 歩後の |∇f| | 2.322e-05 |
| Newton 3 歩で底に近い | true |
| 模型始点は動画測定か | false |
| 印刷 H と J_∇f の差 | `< 1e-12` |
| 印刷 det J | 0.40 |
| 印刷 A'/A | 0.45 |
| |det J − A'/A| | 0.05 |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。動画の未知の場 F は復元しない。

## 計算条件

- 有限差分の点: (1.2, 0.5)
- 勾配の刻み 1e-6、ヘッセの刻み 1e-4
- Newton / 勾配降下の模型始点: (1.6, 1.1)。動画の測定ではない
- 勾配降下の歩幅 α = 0.12、比較は同じ始点から 3 歩
- ヘッセ短編が印刷する鉢の行列 [[4, −2], [−2, 5]] は静止観測。点 p の座標は印刷されない

### 段階

- **01 鉢**: f(x,y)=x⁴/24 + x² − 2xy + (5/2)y² / 一本の関数が勾配・ヤコビアン・ヘッセを載せる。
- **02 勾配**: ∇f は等高線に直交して上る向き / 有限差分と解析勾配を文書化した点で比べる。
- **03 ヤコビアン**: J_F は微小円を楕円へ写す一次近似 / 勾配のヤコビアン J_∇f を同じ格子で取る。
- **04 ヘッセ**: H_f = J_∇f（f が C²） / 印刷された一組の行列は静止観測として残す。
- **05 Newton**: x ← x − H⁻¹ ∇f / 動画は座標を出さない。模型の始点だけを使う。

[計算コード](../fluidlib/jacobian_hessian_sim.py)

## 再現手順

[GIF不要の原稿](jacobian-hessian-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.jacobian_hessian --rich-markdown > docs/jacobian-hessian-rich.md
python -m scripts.jacobian_hessian
python -m unittest discover -s tests -p 'test_jacobian_hessian.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
