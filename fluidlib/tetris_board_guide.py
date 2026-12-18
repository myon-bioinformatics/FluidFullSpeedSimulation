"""Still projections for Tetris-style board acceptance (no animation)."""

from __future__ import annotations

from fluidlib.tetris_board_sim import simulate_tetris_board
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

STEPS = {
    "01 出現": (
        "七種のテトロミノを盤上に出現",
        "色は任意の整数ラベル",
    ),
    "02 回転": (
        "C4 回転 (r,c)→(c,−r)（数学は Aoi）",
        "セル数 4 を保つ",
    ),
    "03 落下・固定": (
        "閉形式の自由落下で lock 時刻（SSIS）",
        "固定後は非弾性 vy=0",
    ),
    "04 ライン消去": (
        "満行を消し、占有セル保存 occupied = placed − removed",
        "再生ループは置かない",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(STEPS, title="テトリス風盤面", guide=True)


def stages_board() -> list:
    cards = (
        {
            "id": "spawn",
            "title": "出現",
            "badge": "7種",
            "lines": ["O I T S Z J L", "任意色", {"text": "機能部のみ", "tone": "tip"}],
        },
        {
            "id": "rotate",
            "title": "回転",
            "badge": "C4",
            "lines": ["群作用", "4 セル保存", {"text": "Aoi tetromino-group", "tone": "tip"}],
        },
        {
            "id": "gravity",
            "title": "重力",
            "badge": "½gt²",
            "badge_tone": "success",
            "lines": ["lock 時刻", "非弾性固定", {"text": "SSIS gravity ref", "tone": "tip"}],
        },
        {
            "id": "clear",
            "title": "消去",
            "badge": "保存",
            "lines": ["満行クリア", "セル数収支", {"text": "FFSS 離散受入", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="テトリス風のつくりかた",
        cards=cards,
        columns=4,
        numbered=True,
        caption="出現・回転・落下・消去を静止カードに並べた。",
        tags=("離散", "テトリス"),
    )


def numeric_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_tetris_board()
    first = data["frames"][0]
    last = data["frames"][-1]
    return state_frames_records(
        {
            "初手": {
                "設置": first["cells_placed_cum"],
                "消去": first["cells_removed_cum"],
                "占有": first["occupied"],
                "t_lock": round(first["t_lock_s"], 6),
            },
            "最終": {
                "設置": last["cells_placed_cum"],
                "消去": last["cells_removed_cum"],
                "占有": last["occupied"],
                "t_lock": round(last["t_lock_s"], 6),
            },
        },
        title="盤面セル収支",
        unit="",
        guide=True,
    )


def compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_tetris_board()
    return compare_records(
        title="セル保存",
        left={
            "label": "設置−消去",
            "metrics": {
                "設置": data["cells_placed"],
                "消去": data["cells_removed"],
            },
            "verdict": "accept" if data["conservation_ok"] else "reject",
        },
        right={
            "label": "占有",
            "metrics": {"占有": data["occupied"]},
            "verdict": "accept" if data["conservation_ok"] else "reject",
        },
        caption="occupied = placed − removed を受け入れる。",
    )
