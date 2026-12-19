# 糸がピンと張った瞬間（静止投影）

短い動画 [糸がピンと張った瞬間、2つの球はどう動く？](https://www.youtube.com/shorts/RuNayGfQ698)
（2016 東大理系: 質量 m と 3m の二球を軽い糸でつなぐ）から、**静止で検査できる主張だけ**を取る。
糸が張った瞬間は弾性撃力（コメントの跳ね返り定数 1）として扱う。アニメーションエンジンや中割は置かない。

張る直前は上球が速さ v1 で上昇し、下球は静止。直後は u1=−v1/2、u2=v1/2。
重心速度 v1/4 は変わらず、そのあと糸は再びたるむ。

## 数値受け入れ

閉形式と弾性衝突の正本は SSIS `taut_string_reference`（`taut_impulse_via_collision` は
`collide_spheres` の e=1）。運動量・運動エネルギー・重心速度の保存、試験の速さ、撃力後のたるみを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| u1（弾性・衝突経由） | -1 m/s |
| u2（弾性・衝突経由） | 1 m/s |
| |u1 − 弾性閉形式| | `< 1e-12` |
| |u2 − 弾性閉形式| | `< 1e-12` |
| |Δ運動量| | `< 1e-12` |
| |ΔKE| | `< 1e-12` |
| |Δ重心速度| | `< 1e-12` |
| |u1 − (−v1/2)| | `< 1e-12` |
| |u2 − v1/2| | `< 1e-12` |
| 撃力後に糸がたるむ | true |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。壁衝突と二体ばねは別模型として残す。

## 計算条件

- 質量: 上球 1 kg、下球 3 kg（試験の m と 3m）
- 張る直前: v1 = 2 m/s、v2 = 0
- 糸の自然長 1 m、時間刻み 0.05 s、張る前 4 歩・張ったあと 4 歩
- 観測は既存格子点のみ。撃力は張った瞬間の離散イベント

### 段階

- **01 たるんだ糸**: 上球 m が速さ v1 で上昇、下球 3m は静止 / 糸はまだ張っておらず、間隔は自然長より短い。
- **02 ピンと張る**: 間隔が自然長に達した瞬間を弾性撃力（跳ね返り定数 1） / 運動量と力学的エネルギーを保存する撃力として扱う。
- **03 直後の速さ**: u1 = −v1/2、u2 = v1/2 / 重心速度 v1/4 は変わらない。
- **04 再びたるむ**: 直後は上球が下向き、下球が上向き / 間隔が縮むので糸は再びたるむ。

[計算コード](../fluidlib/taut_string_sim.py)

## 再現手順

[GIF不要の原稿](taut-string-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.taut_string --rich-markdown > docs/taut-string-rich.md
python -m scripts.taut_string
python -m unittest discover -s tests -p 'test_taut_string.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
