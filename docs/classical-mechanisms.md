# 古典機構の四枚（静止投影）

交叉臂の調速器、扇形歯車とラック、踏板クランク、差動秤の四機構を、
同期ループのギャラリーではなく静止カードと端点コマで残す。

## 機構一覧

- **交叉臂离心调速器** (`governor`): Crossed-arm centrifugal governor — 蒸気機関・旧い原動機の定速
- **扇形齿轮齿条曲柄盘** (`sector`): Crank-disk with toothed sector and rack — 旋盤送り・昇降送り
- **脚踏曲柄飞轮** (`treadle`): Crank with treadle — ミシン・足踏み砥石
- **差动称重梁** (`balance`): Differential weighing beam — てこ秤・配合秤

## 端点の受け入れ（例: 調速器）

| 状態 | θ / rad | スリーブ高さ / m | ボール半径 / m |
|:---|---:|---:|---:|
| 内寄せ | 0.1500 | 0.4112 | 0.1494 |
| 外開き | 0.8500 | 0.7400 | 0.7513 |

閉形式の幾何のみ。慣性・摩擦・歯の噛み合いの動力学は扱わない。

[計算コード](../fluidlib/classical_mechanisms_sim.py)

## 再現手順

[GIF不要の原稿](classical-mechanisms-rich.md) を Better than Word で開ける。Portfolio の TOON を隣に置く。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.classical_mechanisms --rich-markdown > docs/classical-mechanisms-rich.md
python -m scripts.classical_mechanisms
python -m unittest discover -s tests -p 'test_classical_mechanisms.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
