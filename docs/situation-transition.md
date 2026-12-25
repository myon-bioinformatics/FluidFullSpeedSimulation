# 起動・LINE・ICカードの離散再現

三本のショートから、状態が順に進むことと、そのときに要る計算だけを取る。

- [PC起動](https://youtube.com/shorts/3lE61XPC81w)
- [LINE](https://youtube.com/shorts/BijD7oEl7HM)
- [ICカード](https://youtube.com/shorts/ASaiFZ4LE6U)

宣言順の後継、遅れの和、`L / (c / n) = n L / c` は Aoi `research/situation-transition`。光ファイバーの `v = c / n` と `τ = n L / c` は SSIS `fiber_propagation_reference`。カードの起電力は既存の SSIS `faraday_induction_reference`。ここは三つの歩行を静止で受け入れる。アニメーションはしない。

動画は光ファイバーの長さ、屈折率、コイルの電圧、起動の時間を印刷していない。模型の数は再現用で、測定ではない。模型の封印は Letter Sealing ではない。字幕の運賃だけが `1000`、`220`、`780` を言う。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| 起動の SSD 転送 | 4 s |
| ファイバー遅れ | 3.917e-05 s |
| ファイバー遅れと閉形式の差 | 0 |
| 到着までの時間 | 9.231e-03 s |
| 表示された文 | おはよう |
| 精算後の残高 | 780 |
| アニメーションしたか | false |
<!-- /errors -->

起動は電圧が安定するまで CPU を始めない。ロゴの次は SSD からメモリへの読み込みで、デスクトップはサインインの後。LINE は UTF-8 にして模型封印し、中継は平文を見ない。ファイバーの遅れは閉形式と一致する。カードは近づくあいだの磁束変化で起電力が出て、閾値を超えてから入場を書き、出場で精算する。

## 計算条件

- ファイバーは模型 `n = 1.468`、`L = 8000 m`
- Wi-Fi の模型遅延と直列化は光の閉形式ではない
- カードの距離列と閾値 0.001 V は模型
- 残高不足と空の本文は拒否する

```sh
python -m unittest discover -s tests -p 'test_situation_transition.py'
```
