"""Discrete toy model of update-queue overflow corrupting adjacent cells.

FFS layer for github.io #1119.  This is an original, asset-free toy model of
the mechanism only -- a fixed-capacity update queue, a row of neighbouring
memory cells, and one control cell at a known offset past the queue.  Each
frame the queue is rebuilt from that frame's event bytes; when a frame's
load exceeds the capacity, the excess bytes spill into the neighbouring
cells in order.  If the spill reaches the control cell, the byte landing
there is taken from the caller's input stream, i.e. the input starts being
read as control data (the toy analogue of input-as-code).  No game ROM,
assets, addresses or opcodes are modelled.

The closed-form overflow criterion and frame arithmetic live in SSIS
(``frame_queue_reference``); this module is the time-stepped side and the
parameter sweep over capacity / simultaneous-event load.
"""

from collections.abc import Sequence
from typing import Any

from .simulation_inputs import validate_nonnegative_int, validate_positive_int

_MAX_FRAMES = 100_000
_MAX_CELLS = 1_000_000


def _byte(value: int, name: str) -> int:
    result = validate_nonnegative_int(value, name)
    if result > 255:
        raise ValueError(f"{name} must be a byte in 0..255")
    return result


def simulate_queue_overflow(
    capacity_bytes: int = 63,
    *,
    frame_loads_bytes: Sequence[int] = (),
    control_offset_bytes: int = 16,
    input_bytes: Sequence[int] = (),
) -> dict[str, Any]:
    """Step frames of queue loads and report spill / control-cell reach.

    ``control_offset_bytes`` is the distance from the end of the queue to
    the control cell, so the control cell is reached exactly when a frame's
    overflow exceeds that offset.  ``input_bytes`` supplies the byte that
    lands in the control cell on the first reaching frame (cycling if the
    spill is longer than the stream); without it the landing byte is the
    spill position itself, still deterministic.
    """
    capacity = validate_positive_int(capacity_bytes, "capacity_bytes")
    if capacity > _MAX_CELLS:
        raise ValueError(f"capacity_bytes must be <= {_MAX_CELLS}")
    offset = validate_nonnegative_int(control_offset_bytes, "control_offset_bytes")
    loads = [
        validate_nonnegative_int(load, f"frame_loads_bytes[{i}]")
        for i, load in enumerate(frame_loads_bytes)
    ]
    if len(loads) > _MAX_FRAMES:
        raise ValueError(f"frame_loads_bytes must hold at most {_MAX_FRAMES} frames")
    stream = [_byte(b, f"input_bytes[{i}]") for i, b in enumerate(input_bytes)]

    frames: list[dict[str, Any]] = []
    first_overflow_frame = None
    first_control_frame = None
    control_byte = None
    max_overflow = 0
    corrupted_cells: set[int] = set()
    for index, load in enumerate(loads):
        overflow = max(0, load - capacity)
        max_overflow = max(max_overflow, overflow)
        reaches_control = overflow > offset
        if overflow and first_overflow_frame is None:
            first_overflow_frame = index
        if reaches_control and first_control_frame is None:
            first_control_frame = index
            spill_index = offset  # 0-based position inside the spill
            control_byte = (
                stream[spill_index % len(stream)] if stream else spill_index % 256
            )
        corrupted_cells.update(range(overflow))
        frames.append({
            "frame": index,
            "load_bytes": load,
            "overflow_bytes": overflow,
            "reaches_control": reaches_control,
        })
    outcome = (
        "control_reached" if first_control_frame is not None
        else "overflow_only" if first_overflow_frame is not None
        else "fits"
    )
    return {
        "capacity_bytes": capacity,
        "control_offset_bytes": offset,
        "frame_count": len(loads),
        "outcome": outcome,
        "first_overflow_frame": first_overflow_frame,
        "first_control_frame": first_control_frame,
        "control_byte": control_byte,
        "max_overflow_bytes": max_overflow,
        "corrupted_cell_count": len(corrupted_cells),
        "frames": frames,
    }


def sweep_queue_overflow(
    capacities_bytes: Sequence[int],
    frame_loads_bytes: Sequence[int],
    *,
    control_offset_bytes: int = 16,
) -> dict[str, Any]:
    """Outcome grid over queue capacities for one frame-load sequence.

    The threshold structure is exact: a capacity fits iff it is at least the
    peak load, and the control cell is reached iff capacity + offset is
    below the peak load, so the sweep is monotone in capacity.
    """
    rows = []
    for capacity in capacities_bytes:
        result = simulate_queue_overflow(
            capacity,
            frame_loads_bytes=frame_loads_bytes,
            control_offset_bytes=control_offset_bytes,
        )
        rows.append({
            "capacity_bytes": result["capacity_bytes"],
            "outcome": result["outcome"],
            "max_overflow_bytes": result["max_overflow_bytes"],
        })
    peak = max(frame_loads_bytes, default=0)
    return {
        "peak_load_bytes": peak,
        "control_offset_bytes": control_offset_bytes,
        "rows": rows,
    }
