"""Discrete Tetris-style board acceptance (stdlib, no animation).

Functional core only: spawn, C4 rotate, gravity lock via SSIS free-fall,
line clear with cell-count conservation. Colours are arbitrary integers.
``record_tetris_playback`` keeps the same rules and writes the board after
each falling row, lock and clear, so a caller can replay those frames.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import validate_positive_int
from fluidlib.ssis_fresnel_afir_bind import bind_ssis_package_imports

# Seven tetrominoes as (row, col) offsets; colour id is arbitrary.
SHAPES: dict[str, tuple[tuple[int, int], ...]] = {
    "O": ((0, 0), (0, 1), (1, 0), (1, 1)),
    "I": ((0, 0), (0, 1), (0, 2), (0, 3)),
    "T": ((0, 0), (0, 1), (0, 2), (1, 1)),
    "S": ((0, 1), (0, 2), (1, 0), (1, 1)),
    "Z": ((0, 0), (0, 1), (1, 1), (1, 2)),
    "J": ((0, 0), (1, 0), (1, 1), (1, 2)),
    "L": ((0, 2), (1, 0), (1, 1), (1, 2)),
}


def _ssis():
    bind_ssis_package_imports()
    return load_cli_args().load_vendored(
        "ffss_ssis_tetris_piece_gravity",
        Path(__file__).resolve().parents[1] / "vendor/ssis_tetris_piece_gravity_reference.py",
    )


def rotate_cw(cells: tuple[tuple[int, int], ...]) -> tuple[tuple[int, int], ...]:
    """C4: (r, c) → (c, −r), then re-base to min corner."""
    rotated = tuple((c, -r) for r, c in cells)
    min_r = min(r for r, _ in rotated)
    min_c = min(c for _, c in rotated)
    return tuple(sorted((r - min_r, c - min_c) for r, c in rotated))


def clear_full_rows(board: list[list[int]]) -> tuple[list[list[int]], int, int]:
    """Clear full rows; return new board, lines cleared, cells removed."""
    width = len(board[0]) if board else 0
    kept = [row for row in board if any(cell == 0 for cell in row)]
    cleared = len(board) - len(kept)
    cells_removed = cleared * width
    while len(kept) < len(board):
        kept.insert(0, [0] * width)
    return kept, cleared, cells_removed


def _turned(name: str, turns: int) -> tuple[tuple[int, int], ...]:
    cells = SHAPES[name]
    for _ in range(turns % 4):
        cells = rotate_cw(cells)
    return cells


def _lock_row(
    board: list[list[int]],
    cells: tuple[tuple[int, int], ...],
    col0: int,
    row0: int,
) -> int:
    """Last row where ``cells`` still fit, falling from ``row0``."""
    height = len(board)
    width = len(board[0])
    lock_row = height - 1 - max(r for r, _ in cells)
    for trial in range(height):
        ok = True
        for r, c in cells:
            rr, cc = row0 + trial + r, col0 + c
            if rr >= height or cc < 0 or cc >= width or board[rr][cc] != 0:
                ok = False
                break
        if not ok:
            lock_row = row0 + trial - 1
            break
        lock_row = row0 + trial
    return lock_row


def _copy_board(board: list[list[int]]) -> list[list[int]]:
    return [row[:] for row in board]


# Width 8 lets two flat I pieces fill a row. Each step is (shape, clockwise turns, column).
PLAYBACK_WIDTH = 8
PLAYBACK_HEIGHT = 16
PLAYBACK_SCRIPT: tuple[tuple[str, int, int], ...] = (
    ("I", 0, 0),
    ("I", 0, 4),
    ("O", 0, 3),
    ("T", 0, 2),
    ("L", 1, 0),
    ("J", 1, 5),
    ("S", 0, 1),
    ("Z", 0, 4),
)


def record_tetris_playback(
    *,
    width: int = PLAYBACK_WIDTH,
    height: int = PLAYBACK_HEIGHT,
    script: tuple[tuple[str, int, int], ...] = PLAYBACK_SCRIPT,
) -> dict[str, Any]:
    """Record ``tetris-board/v1`` frames for one scripted drop sequence.

    Each frame is a settled board plus the falling piece. The rules are the
    same spawn, C4 turn, SSIS lock time and line clear as ``simulate_tetris_board``.
    No timing and no drawing live here.
    """
    w = validate_positive_int(width, "width")
    h = validate_positive_int(height, "height")
    if w < 4 or h < 4:
        raise ValueError("board must be at least 4×4")
    if not script:
        raise ValueError("script must be nonempty")
    ref = _ssis()
    board = [[0 for _ in range(w)] for _ in range(h)]
    frames: list[dict[str, Any]] = []
    cells_placed = 0
    lines_cleared = 0
    cells_removed = 0
    colour = 1

    def snapshot(piece: str, active: list[list[int]], phase: str, t_lock: float | None) -> None:
        occupied = sum(1 for row in board for cell in row if cell != 0)
        frames.append(
            {
                "board": _copy_board(board),
                "active": [list(cell) for cell in active],
                "colour": colour if active else 0,
                "piece": piece,
                "phase": phase,
                "occupied": occupied,
                "lines": lines_cleared,
                "t_lock_s": t_lock,
            }
        )

    for step in script:
        if not isinstance(step, tuple) or len(step) != 3:
            raise ValueError("each script step is (shape, turns, column)")
        name, turns, col0 = step
        if name not in SHAPES:
            raise ValueError(f"unknown shape {name!r}")
        if isinstance(turns, bool) or not isinstance(turns, int) or turns < 0:
            raise ValueError("turns must be a non-negative integer")
        if isinstance(col0, bool) or not isinstance(col0, int):
            raise ValueError("column must be an integer")
        cells = _turned(name, turns)
        max_c = max(c for _, c in cells)
        if col0 < 0 or col0 + max_c >= w:
            raise ValueError(f"shape {name!r} does not fit at column {col0}")
        row0 = 0
        lock_row = _lock_row(board, cells, col0, row0)
        if lock_row < 0:
            raise ValueError("board overflow")
        fall = ref.time_to_lock(y0_m=float(row0), lock_height_m=float(lock_row))
        for row in range(row0, lock_row + 1):
            active = [[row + r, col0 + c] for r, c in cells]
            snapshot(name, active, "spawn" if row == row0 else "fall", None)
        for r, c in cells:
            board[lock_row + r][col0 + c] = colour
        cells_placed += 4
        snapshot(name, [], "lock", fall["time_to_lock_s"])
        board, cleared, removed = clear_full_rows(board)
        lines_cleared += cleared
        cells_removed += removed
        if cleared:
            snapshot(name, [], "clear", None)
        colour += 1
    occupied = sum(1 for row in board for cell in row if cell != 0)
    return {
        "schema": "tetris-board/v1",
        "width": w,
        "height": h,
        "cells_placed": cells_placed,
        "cells_removed": cells_removed,
        "lines_cleared": lines_cleared,
        "occupied": occupied,
        "conservation_ok": occupied == cells_placed - cells_removed,
        "frames": frames,
    }


def simulate_tetris_board(
    *,
    width: int = 10,
    height: int = 20,
    script: tuple[str, ...] = ("I", "O", "T"),
) -> dict[str, Any]:
    """Run a short scripted drop sequence; accept cell conservation on clear."""
    w = validate_positive_int(width, "width")
    h = validate_positive_int(height, "height")
    if w < 4 or h < 4:
        raise ValueError("board must be at least 4×4")
    if not script:
        raise ValueError("script must be nonempty")
    for name in script:
        if name not in SHAPES:
            raise ValueError(f"unknown shape {name!r}")
    ref = _ssis()
    board = [[0 for _ in range(w)] for _ in range(h)]
    cells_placed = 0
    lines_cleared = 0
    cells_removed = 0
    frames: list[dict[str, Any]] = []
    colour = 1
    for name in script:
        cells = SHAPES[name]
        # Rotate once for non-O to exercise C4; O stays.
        if name != "O":
            cells = rotate_cw(cells)
        # Spawn near top-centre.
        max_c = max(c for _, c in cells)
        col0 = max(0, (w - max_c - 1) // 2)
        row0 = 0
        # Closed-form time-to-lock from spawn row to first collision / floor.
        lock_row = _lock_row(board, cells, col0, row0)
        if lock_row < 0:
            raise ValueError("board overflow")
        fall = ref.time_to_lock(y0_m=float(row0), lock_height_m=float(lock_row))
        for r, c in cells:
            board[lock_row + r][col0 + c] = colour
        cells_placed += 4
        board, cleared, removed = clear_full_rows(board)
        lines_cleared += cleared
        cells_removed += removed
        occupied = sum(1 for row in board for cell in row if cell != 0)
        frames.append(
            {
                "piece": name,
                "lock_row": float(lock_row),
                "t_lock_s": fall["time_to_lock_s"],
                "lines_cleared": float(cleared),
                "occupied": float(occupied),
                "cells_placed_cum": float(cells_placed),
                "cells_removed_cum": float(cells_removed),
            }
        )
        colour += 1
    occupied = sum(1 for row in board for cell in row if cell != 0)
    return {
        "width": float(w),
        "height": float(h),
        "cells_placed": float(cells_placed),
        "cells_removed": float(cells_removed),
        "lines_cleared": float(lines_cleared),
        "occupied": float(occupied),
        "conservation_ok": occupied == cells_placed - cells_removed,
        "frames": frames,
        "board": board,
    }
