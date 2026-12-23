#!/usr/bin/env python3
"""Record Tetris-style board frames for playback (tetris-board/v1).

Responsibility (RFP): FluidFullSpeedSimulation owns the discrete board.
This entry records spawn, fall, lock and clear. Frame timing and Canvas
replay live with the page that plays the record.
"""

from __future__ import annotations

import argparse
import json

from fluidlib.tetris_board_sim import record_tetris_playback

SCHEMA = "tetris-board/v1"


def record_playback() -> dict:
    """Default scripted sequence, including at least one cleared line."""
    return record_tetris_playback()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args(argv)
    print(json.dumps(record_playback(), ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
