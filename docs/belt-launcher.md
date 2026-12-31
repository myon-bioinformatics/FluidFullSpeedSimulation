# 発射機ベルトの離散受入（静止投影）

[発射機を繋げて夢の無限連射マシンを作ってみた！](https://www.youtube.com/shorts/iNmowwAD5oY)
から、**静止で検査できる主張だけ**を取る。手回し不要のモータ駆動ベルト、傾斜マガジン、
逆勾配トリガ、有限弾倉。巻き戻しの散乱は詰まりゲートとして残す。
アニメーションエンジンや中割は置かない。タイトルの無限連射は、空倉後に fired が
magazine で止まることで否定する。

この原稿は段階を番号付きカードと手送りコマ、残弾の階段とベルト位置を `spatial`、
有限と無限を `compare` で残す。

## 数値受け入れ

閉形式の正本は SSIS `belt_launcher_reference`（1 発の飛距離は `spring_launch_reference`）。
fired + remaining = magazine、隣り合う発射の遅れ T、空倉後の追加発射 0、
急な送りの詰まりで fired が増えないことを確認する。

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| マガジン容量 | 12 |
| 最終 fired | 12 |
| 最終 remaining | 0 |
| 保存誤差 最大 | `< 1e-12` |
| 遅れ T 残差 最大 | `< 1e-12` s |
| 格子上の遅れ残差 最大 | `< 1e-12` s |
| 空倉後の追加発射 | 0 |
| 無限連射を否定 | True |
| 詰まり時 fired | 0 |
| 1 発 Verlet 相対エネルギー誤差 | 4.352e-07 |
| 1 発 \|閉形式飛距離 − Verlet\| | 3.547e-07 m |
<!-- /errors -->

差は離散標本の丸めであり、連続極限の証明ではない。実機のモータ曲線や弾の空気抵抗は扱わない。

## 計算条件

- マガジン: 12 発（ショートの有限レール。SSIS 既定 30 発も有限）
- ω = 2 rad/s、pitch = 0.032 m、sprocket r = 0.016 m → T = 1 s
- 送り角 32°、許容 40°。詰まり例は 55°（等号は詰まらない）
- 格子 dt = 0.1 s。観測は既存格子点のみ。空倉後 2 s まで保持

### 機構の段階

- **01 有限弾倉**: 傾斜レールの灰色弾は数えられる / 無限連射の主張を、空倉後の fired 頭打ちで否定する。
- **02 モータ送り**: ベルト速さ v = ω r / 周期 T = pitch / v。手回しは要らない。
- **03 等遅延**: 発射時刻 t_k = t0 + k T / 既存格子点だけで遅れ T を受入。中割はしない。
- **04 保存**: fired + remaining + jammed = magazine / 空倉では remaining=0、fired=magazine。
- **05 詰まり**: 送り角が許容より急なら給弾しない / fired は増えず、残弾はマガジンに残る。

[計算コード](../fluidlib/belt_launcher_sim.py)

## 再現手順

[GIF不要の原稿](belt-launcher-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.belt_launcher --rich-markdown > docs/belt-launcher-rich.md
python -m scripts.belt_launcher
python -m unittest discover -s tests -p 'test_belt_launcher.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
