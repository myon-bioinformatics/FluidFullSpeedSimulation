# テトリス風盤面の離散受入（静止投影）

出現・C4回転・自由落下固定・ライン消去の機能部だけを受け入れる。色は任意。
重力閉形式は SciSeqInfSuites、テトロミノ群は Aoi。
同じ規則で、落下の各行・固定・消去の盤面を `tetris-board/v1` として記録する（`fluidlib.tetris_board_sim.record_tetris_playback`）。再生の時刻と描画はここには置かない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 設置セル | 12 |
| 消去セル | 0 |
| 占有 | 12 |
| 保存 OK | True |
| ライン消去 | 0 |

[計算コード](../fluidlib/tetris_board_sim.py)

## 再現手順

[GIF不要の原稿](tetris-board-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.tetris_board --rich-markdown > docs/tetris-board-rich.md
python -m scripts.tetris_board
python -m scripts.tetris_board --playback-json
python -m unittest discover -s tests -p 'test_tetris_board.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
