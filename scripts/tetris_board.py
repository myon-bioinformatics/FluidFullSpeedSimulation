"""Publish still-projection docs for Tetris-style board acceptance."""
from __future__ import annotations

import json
from pathlib import Path

from fluidlib.tetris_board_guide import (
    compare,
    lesson_records,
    numeric_frames,
    stages_board,
)
from fluidlib.tetris_board_sim import record_tetris_playback, simulate_tetris_board
from fluidlib.timeline import still_projection, template_doc_main

DOC = Path(__file__).resolve().parents[1] / "docs/tetris-board.md"


def observations():
    return simulate_tetris_board()


def rich_markdown(*, toon) -> str:
    result = observations()
    blocks = [
        ("レッスン", lesson_records()),
        ("つくりかた", stages_board()),
        ("数値コマ", numeric_frames(result)),
        ("比較", compare(result)),
    ]

    return still_projection(DOC.read_text(encoding="utf-8").split("## 再現手順", 1)[0].rstrip() + "\n", blocks, toon=toon)


def template() -> str:
    result = observations()
    return f"""# テトリス風盤面の離散受入（静止投影）

出現・C4回転・自由落下固定・ライン消去の機能部だけを受け入れる。色は任意。
重力閉形式は SciSeqInfSuites、テトロミノ群は Aoi。
同じ規則で、落下の各行・固定・消去の盤面を `tetris-board/v1` として記録する（`fluidlib.tetris_board_sim.record_tetris_playback`）。再生の時刻と描画はここには置かない。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 設置セル | {result['cells_placed']:.0f} |
| 消去セル | {result['cells_removed']:.0f} |
| 占有 | {result['occupied']:.0f} |
| 保存 OK | {result['conservation_ok']} |
| ライン消去 | {result['lines_cleared']:.0f} |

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
"""


def main(argv=None):
    def _rich():
        import toon_format as toon
        return rich_markdown(toon=toon)

    def playback_json():
        return json.dumps(record_tetris_playback(), ensure_ascii=False, separators=(",", ":")) + "\n"

    return template_doc_main(DOC, template, _rich, __doc__, argv=argv,
                             stdout_modes={"--playback-json": (playback_json, "Write tetris-board/v1 frames to stdout")})


if __name__ == "__main__":
    raise SystemExit(main())
