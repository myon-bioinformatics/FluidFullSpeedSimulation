"""Renderer-independent sparse grid placement.

Templates are immutable cell offsets; instances refer to template IDs rather
than copying geometry. Occupancy is derived from the current placements, not
stored as a second mutable state. There are no game, capture, gravity, turn,
clock, renderer or history rules here. Tetris uses the shared fit predicate
and C4 rotation for its existing gravity/line-clear model.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from typing import Any

from fluidlib.simulation_inputs import validate_nonnegative_int, validate_positive_int

Cell = tuple[int, int]
Footprint = tuple[Cell, ...]


def rotate_cw(cells: Footprint) -> Footprint:
    """C4: (r, c) → (c, −r), then re-base to min corner."""
    rotated = tuple((c, -r) for r, c in cells)
    min_r = min(r for r, _ in rotated)
    min_c = min(c for _, c in rotated)
    return tuple(sorted((r - min_r, c - min_c) for r, c in rotated))


def cells_fit(cells: Footprint, row: int, column: int, width: int, height: int,
              blocked: Callable[[Cell], bool]) -> bool:
    """Check translated, validated offsets against bounds and existing occupancy."""
    for r, c in cells:
        rr, cc = row + r, column + c
        if not (0 <= rr < height and 0 <= cc < width) or blocked((rr, cc)):
            return False
    return True


def _name(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return value


def _footprint(value: Any) -> Footprint:
    if not isinstance(value, (tuple, list)) or not value:
        raise ValueError("template needs a nonempty footprint")
    out = []
    for cell in value:
        if not isinstance(cell, (tuple, list)) or len(cell) != 2:
            raise ValueError("cell must contain row and column offsets")
        out.append(tuple(validate_nonnegative_int(x, "offset") for x in cell))
    cells = tuple(sorted(out))
    if len(set(cells)) != len(cells) or min(r for r, _ in cells) or min(c for _, c in cells):
        raise ValueError("footprint must have unique cells based at its minimum corner")
    return value if isinstance(value, tuple) and cells == value else cells


@dataclass(frozen=True, slots=True)
class Placement:
    id: str
    template: str
    row: int
    column: int
    quarter_turn: int = 0
    variant: str = ""

    def __post_init__(self) -> None:
        _name(self.id, "instance id")
        _name(self.template, "template id")
        validate_nonnegative_int(self.row, "row")
        validate_nonnegative_int(self.column, "column")
        if validate_nonnegative_int(self.quarter_turn, "quarter_turn") > 3:
            raise ValueError("quarter_turn must be 0..3")
        if not isinstance(self.variant, str):
            raise ValueError("variant must be a string")


@dataclass(frozen=True, slots=True)
class PlacementBoard:
    width: int
    height: int
    templates: tuple[tuple[str, Footprint], ...]
    placements: tuple[Placement, ...] = ()

    def __post_init__(self) -> None:
        validate_positive_int(self.width, "width")
        validate_positive_int(self.height, "height")
        if not isinstance(self.templates, tuple) or not self.templates:
            raise ValueError("templates must be a nonempty tuple")
        normalized = []
        names = set()
        for item in self.templates:
            if not isinstance(item, (tuple, list)) or len(item) != 2:
                raise ValueError("template must contain an id and footprint")
            name = _name(item[0], "template id")
            if name in names:
                raise ValueError("duplicate template id")
            names.add(name)
            normalized.append((name, _footprint(item[1])))
        normalized = tuple(normalized)
        if normalized != self.templates:
            object.__setattr__(self, "templates", normalized)
        if not isinstance(self.placements, tuple):
            raise ValueError("placements must be a tuple")
        self.occupancy()  # Reject the entire invalid state, rather than partially placing it.

    def occupancy(self) -> dict[Cell, str]:
        """Return a fresh mapping of occupied cells to instance IDs."""
        templates = dict(self.templates)
        occupied: dict[Cell, str] = {}
        ids: set[str] = set()
        for instance in self.placements:
            if not isinstance(instance, Placement):
                raise ValueError("placement must be a Placement")
            if instance.id in ids or instance.template not in templates:
                raise ValueError("duplicate instance id or unknown template")
            ids.add(instance.id)
            cells = templates[instance.template]
            for _ in range(instance.quarter_turn):
                cells = rotate_cw(cells)
            if not cells_fit(cells, instance.row, instance.column, self.width, self.height,
                             occupied.__contains__):
                raise ValueError("placement is outside the board or overlaps")
            for r, c in cells:
                occupied[instance.row + r, instance.column + c] = instance.id
        return occupied

    def place(self, instance: Placement) -> PlacementBoard:
        return replace(self, placements=self.placements + (instance,))

    def move(self, instance_id: str, row: int, column: int,
             quarter_turn: int | None = None) -> PlacementBoard:
        """Place an existing instance elsewhere; no move legality or automatic capture."""
        if not any(p.id == instance_id for p in self.placements):
            raise ValueError("unknown instance id")
        return replace(self, placements=tuple(
            replace(p, row=row, column=column,
                    quarter_turn=p.quarter_turn if quarter_turn is None else quarter_turn)
            if p.id == instance_id else p for p in self.placements))

    def swap(self, first_id: str, second_id: str) -> PlacementBoard:
        """Explicitly exchange two instance origins; retain their own orientations."""
        by_id = {p.id: p for p in self.placements}
        if first_id == second_id or first_id not in by_id or second_id not in by_id:
            raise ValueError("swap needs two distinct existing instance ids")
        first, second = by_id[first_id], by_id[second_id]
        return replace(self, placements=tuple(
            replace(p, row=second.row, column=second.column) if p.id == first_id
            else replace(p, row=first.row, column=first.column) if p.id == second_id
            else p for p in self.placements))

    def replace_at(self, instance_id: str, removed_id: str) -> PlacementBoard:
        """Explicit atomic replacement at the removed instance's origin.

        The caller declares both IDs; no target is inferred from overlap and no
        capture, turn or game rule is decided by this placement primitive.
        """
        by_id = {p.id: p for p in self.placements}
        if instance_id == removed_id or instance_id not in by_id or removed_id not in by_id:
            raise ValueError("replacement needs two distinct existing instance ids")
        removed = by_id[removed_id]
        return replace(self, placements=tuple(
            replace(p, row=removed.row, column=removed.column) if p.id == instance_id else p
            for p in self.placements if p.id != removed_id))

    def remove(self, instance_id: str) -> PlacementBoard:
        """Explicit removal for the caller's placement action; no implicit capture."""
        if not any(p.id == instance_id for p in self.placements):
            raise ValueError("unknown instance id")
        return replace(self, placements=tuple(p for p in self.placements if p.id != instance_id))

    def record(self) -> dict[str, Any]:
        """One plain data record for the existing JSON/TOON codec; no derived occupancy."""
        return {
            "schema": "grid-placement/1", "width": self.width, "height": self.height,
            "templates": [{"id": name, "cells": [list(cell) for cell in cells]}
                          for name, cells in self.templates],
            "placements": [{"id": p.id, "template": p.template, "row": p.row,
                            "column": p.column, "quarter_turn": p.quarter_turn,
                            "variant": p.variant} for p in self.placements],
        }

    @classmethod
    def from_record(cls, record: Mapping[str, Any]) -> PlacementBoard:
        if (not isinstance(record, Mapping) or set(record) !=
                {"schema", "width", "height", "templates", "placements"}
                or record["schema"] != "grid-placement/1"):
            raise ValueError("invalid grid-placement/1 record")
        try:
            templates = record["templates"]
            placements = record["placements"]
            if not isinstance(templates, list) or not isinstance(placements, list):
                raise ValueError("templates and placements must be lists")
            if any(not isinstance(row, Mapping) or set(row) != {"id", "cells"} for row in templates):
                raise ValueError("invalid template record")
            if any(not isinstance(row, Mapping) or set(row) !=
                   {"id", "template", "row", "column", "quarter_turn", "variant"} for row in placements):
                raise ValueError("invalid placement record")
            return cls(record["width"], record["height"],
                       tuple((row["id"], _footprint(row["cells"])) for row in templates),
                       tuple(Placement(**row) for row in placements))
        except (KeyError, TypeError) as error:
            raise ValueError("invalid grid-placement/1 record") from error
