# コッククロフト・ウォルトン回路（静止投影）

スイッチを `+1 V` と `-1 V` のあいだで切り替える梯子。動画は再生しない。

- 見られたコマの電源は `+1 V`、`-1 V`、接地点は `0 V`
- 導通しているダイオードの両端は `1 V`。左下のコンデンサーは `?`
- 一段目の最初の切り替えは、直後と落ち着きで `0, 1`、`1, 1`、`1, -1`、`0, 0`（単位は V）
- 三段の梯子は、切り替えを重ねると `P5 = 5 V`、`P6 = 7 V` に近づく

閉形式の正本は SSIS `cockcroft_walton_reference`。恒等式は Aoi `research/cockcroft-walton`。

```sh
python -m unittest discover -s tests -p 'test_cockcroft_walton.py'
```
