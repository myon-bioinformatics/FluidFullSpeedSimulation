"""Project existing observation rows into portable rich-Markdown figure records.

DRAgoWing gets multi-series chart arguments; ascii_artist gets terminal, frames,
bento, compare and card-board payloads. No gif-series or animation engines live here.
"""

import argparse
from functools import cache
from pathlib import Path

from fluidlib import load_cli_args
from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int


def transition_rows(rows, *, time_key: str = "time_s") -> dict:
    """Give an observation walk an axis that still advances.

    When the recorded time strictly increases, that time stays the axis.
    A missing clock, or a slice whose time does not advance, uses the
    step count. A hop with a positive duration also records ``1/t``.
    """
    if not isinstance(rows, (list, tuple)) or not rows:
        raise ValueError("transition rows must be a nonempty sequence")
    prepared = []
    previous = None
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise ValueError("each transition row must be an observation")
        item = dict(row)
        item["step"] = index
        moment = item.get(time_key)
        rate = None
        if (
            isinstance(moment, (int, float)) and not isinstance(moment, bool)
            and isinstance(previous, (int, float)) and not isinstance(previous, bool)
            and moment > previous
        ):
            rate = 1.0 / (moment - previous)
        item["rate_per_s"] = rate
        prepared.append(item)
        if isinstance(moment, (int, float)) and not isinstance(moment, bool):
            previous = moment
    times = [row.get(time_key) for row in prepared]
    timed = (
        all(isinstance(moment, (int, float)) and not isinstance(moment, bool) for moment in times)
        and all(later > earlier for earlier, later in zip(times, times[1:]))
    )
    return {"axis": time_key if timed else "step", "rows": prepared}


def timeline_chart(cases: dict, *, y: str | tuple[str, ...], label: str, unit: str,
                   x: str = "step", x_label: str | None = None, x_unit: str = "",
                   decrease: bool = False, reference: str | None = None) -> dict:
    """Compare a quantity or a sum of like-unit compartments on a common grid.

    A decrease is first observation minus current value, including negative
    changes. A reference is subtracted after that operation. No simulation,
    interpolation, unit conversion or reordering takes place here.
    """
    fields = (y,) if isinstance(y, str) else y
    if not isinstance(fields, tuple) or not fields:
        raise ValueError("y must name one or more fields")
    if not isinstance(cases, dict) or not cases:
        raise ValueError("at least one case is required")
    if x_label is None:
        x_label = "計算ステップ" if x == "step" else x
    if not all(isinstance(s, str) and s.strip() for s in (x, x_label, label, *fields, *cases)):
        raise ValueError("field names and labels must be nonempty text")
    if len(set(fields)) != len(fields) or x in fields:
        raise ValueError("each observed field must be distinct")
    if not isinstance(unit, str) or not isinstance(x_unit, str) or type(decrease) is not bool:
        raise ValueError("units must be text and decrease must be boolean")
    if reference is not None and (not isinstance(reference, str) or reference not in cases or len(cases) < 2):
        raise ValueError("reference requires a named baseline and another case")

    series = []
    for name, rows in cases.items():
        if not isinstance(rows, (list, tuple)) or not rows:
            raise ValueError(f"{name}: no observations")
        xs, ys = [], []
        for row in rows:
            if not isinstance(row, dict) or not all(key in row for key in (x, *fields)):
                raise ValueError(f"{name}: missing observation")
            t = row[x]
            if x == "step":
                validate_nonnegative_int(t, x)
            else:
                validate_finite(t, x)
            if xs and t <= xs[-1]:
                raise ValueError(f"{name}: timeline must increase")
            xs.append(t)
            for key in fields:
                validate_finite(row[key], key)
            ys.append(sum(row[key] for key in fields))
        if series and xs != series[0]["x"]:
            raise ValueError(f"{name}: different observation grid")
        if decrease:
            ys = [ys[0] - v for v in ys]
        series.append({"name": name, "x": xs, "y": ys})

    if decrease:
        label += "の純減量（初回 − 現在）"
    if reference is not None:
        base = next(s["y"] for s in series if s["name"] == reference)
        series = [s for s in series if s["name"] != reference]
        for s in series:
            s["y"] = [v - b for v, b in zip(s["y"], base, strict=True)]
        label += f"（各条件 − {reference}）"
    for s in series:
        for value in s["y"]:
            validate_finite(value, label)
    axes = {"x": {"label": x_label, "unit": x_unit, "type": "discrete" if x == "step" else "continuous"},
            "y": {"label": label, "unit": unit, "type": "continuous"}}
    return {"title": label, "axes": axes, "series": series}


def timeline_views(cases: dict, **options) -> dict:
    """Share one projection between DRAgoWing and ascii_artist's 64-screen groups."""
    chart = timeline_chart(cases, **options)
    x, y = chart["axes"]["x"], chart["axes"]["y"]
    series = chart["series"]
    screens = []
    for i, t in enumerate(series[0]["x"]):
        if i % 64 == 0:
            screens.append({"title": chart["title"], "frames": []})
        lines = [f'{s["name"]}  {s["y"][i]} {y["unit"]}'.rstrip() for s in series]
        screens[-1]["frames"].append({"label": f'{x["label"]} {t} {x["unit"]}'.rstrip(), "lines": lines})
    return {"chart": chart, "terminal": screens}


def timeline_records(cases: dict, **options) -> list:
    """Portable rich-Markdown TOON records: static multi-series plus hand-stepped terminals.

    Returns ``[{"multi-series": chart}, {"terminal": screen}, ...]`` for a host that
    dumps each item into a ``toon`` fence (PSWB RenderMarket / Markdown). No
    ``gif-series``, GIF bytes or animation engine: the chart is a still figure and
    each terminal screen is scrolled by hand (ascii_artist's 1..64 frames).
    """
    views = timeline_views(cases, **options)
    return [{"multi-series": views["chart"]},
            *({"terminal": screen} for screen in views["terminal"])]


def _keyframe_indices(length: int, picks, count) -> tuple[int, ...]:
    """Choose 2–8 observation indices. ``picks`` wins; else evenly spaced ``count``."""
    if picks is not None:
        if count is not None:
            raise ValueError("picks and count cannot both be set")
        if not isinstance(picks, (list, tuple)) or not picks:
            raise ValueError("picks must name observation indices")
        indices = []
        for item in picks:
            validate_nonnegative_int(item, "picks")
            if item >= length:
                raise ValueError("picks index is outside the observation grid")
            if indices and item <= indices[-1]:
                raise ValueError("picks must increase")
            indices.append(item)
        if not 2 <= len(indices) <= 8:
            raise ValueError("still frames need 2 to 8 keyframes")
        return tuple(indices)
    if length < 2:
        raise ValueError("still frames need at least two observations")
    if count is None:
        count = min(8, length)
    validate_nonnegative_int(count, "count")
    if not 2 <= count <= 8:
        raise ValueError("still frames need 2 to 8 keyframes")
    if count > length:
        raise ValueError("count exceeds the observation grid")
    return tuple(sorted(sample_indices(length - 1, count, ties="up")))


@cache
def _panels():
    return load_cli_args().load_vendored(
        "ffss_observation_panels", Path(__file__).resolve().parents[1] / "vendor/observation_panels.py"
    )


def _value_lines(series: list, index: int, unit: str) -> list[str]:
    return [f'{s["name"]}  {s["y"][index]} {unit}'.rstrip() for s in series]


def still_frames_records(cases: dict, *, picks=None, count: int | None = None,
                         tabs: bool = False, guide: bool = False,
                         numbered: bool | None = None, body: str = "terminal",
                         durations_ms=None, **options) -> list:
    """Portable rich-Markdown still frames that replace tween/selection animation.

    Returns ``[{"frames": {...}}]`` for ascii_artist's ``frames`` kind (2–8 panels).
    Optional ``tabs`` marks one active label without Motion/Anime transitions;
    ``guide`` uses native radios for hand-stepped walkthroughs. ``body`` chooses
    ``terminal`` (default) or ``checklist``. ``durations_ms`` is authored timing
    kept as static metadata (HTML/text retain it; nothing animates here). No
    Remotion, Lottie, ``gif-series`` or property tween.
    """
    return _chart_frames(timeline_chart(cases, **options), picks=picks, count=count, tabs=tabs,
                         guide=guide, numbered=numbered, body=body, durations_ms=durations_ms)


def _chart_frames(chart, *, picks, count=None, tabs=False, guide=False, numbered=None,
                  body="terminal", durations_ms=None):
    x_axis, y_axis = chart["axes"]["x"], chart["axes"]["y"]
    series = chart["series"]
    indices = _keyframe_indices(len(series[0]["x"]), picks, count)
    panels = []
    for index in indices:
        t = series[0]["x"][index]
        label = f'{t} {x_axis["unit"]}'.rstrip() if tabs or guide else (
            f'{x_axis["label"]} {t} {x_axis["unit"]}'.rstrip())
        heading = f'{x_axis["label"]} {t} {x_axis["unit"]}'.rstrip()
        lines = _value_lines(series, index, y_axis["unit"])
        panels.append((label, heading, lines))
    return [_panels().observation_frames(
        chart["title"], panels, body=body, tabs=tabs, guide=guide,
        numbered=numbered, durations_ms=durations_ms)]


def state_frames_records(states: dict, *, title: str, unit: str = "",
                         tabs: bool = False, guide: bool = False,
                         numbered: bool | None = None, body: str = "checklist",
                         durations_ms=None) -> list:
    """Show discrete named states as still frames instead of an opacity crossfade.

    ``states`` maps a state label to a nonempty mapping of metric name → finite
    number. Both (or all) states stay visible as panels; there is no mid-tween
    text snap. Body is ``checklist`` (default) or ``terminal``.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(unit, str):
        raise ValueError("unit must be text")
    if not isinstance(states, dict) or not 2 <= len(states) <= 8:
        raise ValueError("still frames need 2 to 8 named states")
    panels = []
    metric_names = None
    for name, metrics in states.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("state labels must be nonempty text")
        if not isinstance(metrics, dict) or not metrics:
            raise ValueError(f"{name}: no metrics")
        if any(not isinstance(key, str) or not key.strip() for key in metrics):
            raise ValueError(f"{name}: metric names must be nonempty text")
        keys = tuple(metrics)
        if metric_names is None:
            metric_names = keys
        elif keys != metric_names:
            raise ValueError(f"{name}: metrics must match the first state")
        lines = []
        for key, value in metrics.items():
            validate_finite(value, key)
            lines.append(f"{key}  {value} {unit}".rstrip())
        panels.append((name, name, lines))
    return [_panels().observation_frames(
        title, panels, body=body, tabs=tabs, guide=guide,
        numbered=numbered, durations_ms=durations_ms)]


def lesson_frames_records(steps: dict, *, title: str,
                          tabs: bool = False, guide: bool = True,
                          numbered: bool | None = None, body: str = "checklist",
                          durations_ms=None) -> list:
    """Named lesson steps as still frames (text lines, no numeric metrics).

    Maps an animated step carousel to portable ``frames`` with ``guide`` (default)
    or ``tabs``. Each value is a nonempty sequence of nonempty text lines shown
    as checklist/terminal items. No Motion/Anime transitions.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(steps, dict) or not 2 <= len(steps) <= 8:
        raise ValueError("still frames need 2 to 8 named steps")
    panels = []
    for name, lines in steps.items():
        if not isinstance(name, str) or not name.strip():
            raise ValueError("step labels must be nonempty text")
        if isinstance(lines, str):
            lines = (lines,)
        if not isinstance(lines, (list, tuple)) or not lines:
            raise ValueError(f"{name}: no lesson lines")
        if any(not isinstance(line, str) or not line.strip() for line in lines):
            raise ValueError(f"{name}: lesson lines must be nonempty text")
        panels.append((name, name, list(lines)))
    return [_panels().observation_frames(
        title, panels, body=body, tabs=tabs, guide=guide,
        numbered=numbered, durations_ms=durations_ms)]


def _nested_extent(grid, depth: int, *, label: str) -> int:
    """Product of nested sequence lengths at a fixed depth (rank-0 scalar → 1)."""
    if depth == 0:
        validate_finite(grid, label)
        return 1
    if not isinstance(grid, (list, tuple)) or not grid:
        raise ValueError(f"{label}: values must be a nonempty nested sequence")
    width = len(grid)
    if depth == 1:
        for item in grid:
            validate_finite(item, label)
        return width
    child = _nested_extent(grid[0], depth - 1, label=label)
    for item in grid[1:]:
        if _nested_extent(item, depth - 1, label=label) != child:
            raise ValueError(f"{label}: rectangular values required")
    return width * child


def _lookup_address(grid, path: tuple[int, ...], *, label: str):
    """Read one finite entry with 1-based indices (scalar when ``path`` is empty)."""
    cursor = grid
    for index in path:
        if not isinstance(cursor, (list, tuple)):
            raise ValueError(f"{label}: address leaves the value grid")
        validate_nonnegative_int(index, "address")
        if index < 1 or index > len(cursor):
            raise ValueError(f"{label}: address index out of range")
        cursor = cursor[index - 1]
    validate_finite(cursor, label)
    return cursor


def _shared_rank(name: str, rank: dict, address: dict) -> tuple[str, object, int]:
    """Resolve one rank at a shared address → (line label, value, component count)."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("rank labels must be nonempty text")
    if not isinstance(rank, dict):
        raise ValueError(f"{name}: rank must be a mapping")
    required = ("indices", "values")
    if any(key not in rank for key in required):
        raise ValueError(f"{name}: each rank needs indices and values")
    unknown = set(rank) - {"indices", "values"}
    if unknown:
        raise ValueError(f"{name}: unknown rank fields: {sorted(unknown)}")
    indices = rank["indices"]
    if not isinstance(indices, (list, tuple)) or any(
            not isinstance(item, str) or not item.strip() for item in indices):
        raise ValueError(f"{name}: indices must be nonempty-text names")
    if len(set(indices)) != len(indices):
        raise ValueError(f"{name}: index names must be unique")
    missing = [item for item in indices if item not in address]
    if missing:
        raise ValueError(f"{name}: address is missing {missing[0]}")
    path = tuple(address[item] for item in indices)
    count = _nested_extent(rank["values"], len(indices), label=name)
    value = _lookup_address(rank["values"], path, label=name)
    if indices:
        line = f"{name}({' '.join(f'{k}={v}' for k, v in zip(indices, path, strict=True))})"
    else:
        line = name
    return line, value, count


def shared_address_records(ranks: dict, *, title: str, addresses: dict,
                           unit: str = "", tabs: bool = False, guide: bool = False,
                           numbered: bool | None = None, body: str = "checklist",
                           durations_ms=None) -> list:
    """One shared multi-index address; each rank reads only the indices it needs.

    Replaces synchronized highlight animation across scalar / vector / matrix /
    higher-rank panels (one global ``i,j,k,…`` bar driving every row). ``ranks``
    maps a label to ``{"indices": (...names...), "values": grid}``. Rank 0 uses
    ``indices=()`` and a finite scalar; higher ranks use a rectangular nested
    sequence whose depth matches ``indices``. Address entries are 1-based.
    ``addresses`` maps 2–8 frame labels to the shared index mapping (same keys).
    Emit ``guide`` / ``tabs`` still frames — no Motion/Anime sync loop.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(unit, str):
        raise ValueError("unit must be text")
    if not isinstance(ranks, dict) or not 1 <= len(ranks) <= 8:
        raise ValueError("shared address needs 1 to 8 ranks")
    if not isinstance(addresses, dict) or not 2 <= len(addresses) <= 8:
        raise ValueError("still frames need 2 to 8 named addresses")
    index_names = None
    panels = []
    for frame, address in addresses.items():
        if not isinstance(frame, str) or not frame.strip():
            raise ValueError("address labels must be nonempty text")
        if not isinstance(address, dict) or not address:
            raise ValueError(f"{frame}: address needs index values")
        if any(not isinstance(key, str) or not key.strip() for key in address):
            raise ValueError(f"{frame}: index names must be nonempty text")
        keys = tuple(address)
        if index_names is None:
            index_names = keys
            overlap = set(ranks) & set(index_names)
            if overlap:
                raise ValueError(f"rank labels collide with indices: {sorted(overlap)}")
        elif keys != index_names:
            raise ValueError(f"{frame}: address keys must match the first address")
        for key, value in address.items():
            validate_nonnegative_int(value, key)
            if value < 1:
                raise ValueError(f"{frame}: address indices are 1-based")
        # Index lines stay unitless; only selected rank values take ``unit``.
        lines = [f"{key}  {address[key]}" for key in index_names]
        for name, rank in ranks.items():
            _label, value, _count = _shared_rank(name, rank, address)
            lines.append(f"{name}  {value} {unit}".rstrip())
        panels.append((frame, frame, lines))
    return [_panels().observation_frames(
        title, panels, body=body, tabs=tabs, guide=guide,
        numbered=numbered, durations_ms=durations_ms)]


def shared_address_bento_records(ranks: dict, *, title: str, address: dict,
                                 unit: str = "", columns: int | None = None,
                                 narrow: int | None = None) -> list:
    """Same shared address as a static bento: one card per rank (no sync tween).

    Each card keeps the selected entry and the rectangular component count for
    that rank. Optional ``columns`` / ``narrow`` match ``bento_records``.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(unit, str):
        raise ValueError("unit must be text")
    if not isinstance(ranks, dict) or not 1 <= len(ranks) <= 16:
        raise ValueError("bento needs 1 to 16 ranks")
    if not isinstance(address, dict) or not address:
        raise ValueError("address needs index values")
    if any(not isinstance(key, str) or not key.strip() for key in address):
        raise ValueError("index names must be nonempty text")
    for key, value in address.items():
        validate_nonnegative_int(value, key)
        if value < 1:
            raise ValueError("address indices are 1-based")
    if columns is not None:
        validate_nonnegative_int(columns, "columns")
        if not 1 <= columns <= 6:
            raise ValueError("columns must be 1 to 6")
    if narrow is not None:
        validate_nonnegative_int(narrow, "narrow")
        if narrow not in (1, 2):
            raise ValueError("narrow columns must be 1 or 2")
        if columns is not None and narrow > columns:
            raise ValueError("narrow columns cannot exceed columns")

    cards = []
    ids = []
    for name, rank in ranks.items():
        label, value, count = _shared_rank(name, rank, address)
        if name in ids:
            raise ValueError("rank labels must be unique")
        ids.append(name)
        lines = [
            f"選択  {value} {unit}".rstrip(),
            f"成分数  {count}",
        ]
        body = _panels().observation_body(
            "checklist", title=name, heading=label, lines=lines)
        cards.append({"id": name, "label": name, "body": body})
    record = {"title": title, "cards": cards}
    if columns is not None:
        record["columns"] = columns
    if narrow is not None:
        record["narrow"] = {"columns": narrow}
    return [{"bento": record}]


def bento_records(cases: dict, *, title: str, panels, x: str = "step",
                  pick: int | None = None, columns: int | None = None,
                  narrow: int | None = None, **options) -> list:
    """One shared observation instant as an ascii_artist bento of still cards.

    Each panel is ``{"id", "y", "label", "unit"}`` plus optional ``tone``,
    ``col_span`` and ``row_span``. Values come from every case at ``pick``
    (default: last index on the shared grid). This replaces a spring/cursor
    widget showcase with a static multi-card layout — no Motion/Anime/Lottie.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(panels, (list, tuple)) or not 1 <= len(panels) <= 16:
        raise ValueError("bento needs 1 to 16 panels")
    if columns is not None:
        validate_nonnegative_int(columns, "columns")
        if not 1 <= columns <= 6:
            raise ValueError("columns must be 1 to 6")
    if narrow is not None:
        validate_nonnegative_int(narrow, "narrow")
        if narrow not in (1, 2):
            raise ValueError("narrow columns must be 1 or 2")
        if columns is not None and narrow > columns:
            raise ValueError("narrow columns cannot exceed columns")

    charts = []
    ids = []
    for panel in panels:
        if not isinstance(panel, dict):
            raise ValueError("each panel must be a mapping")
        required = ("id", "y", "label", "unit")
        if any(key not in panel for key in required):
            raise ValueError("each panel needs id, y, label and unit")
        panel_id = panel["id"]
        if not isinstance(panel_id, str) or not panel_id.strip():
            raise ValueError("panel id must be nonempty text")
        if panel_id in ids:
            raise ValueError("panel ids must be unique")
        ids.append(panel_id)
        unknown = set(panel) - {"id", "y", "label", "unit", "tone", "col_span", "row_span"}
        if unknown:
            raise ValueError(f"unknown panel fields: {sorted(unknown)}")
        chart_options = {**options, "x": x, "y": panel["y"],
                         "label": panel["label"], "unit": panel["unit"]}
        charts.append((panel, timeline_chart(cases, **chart_options)))

    grid = charts[0][1]["series"][0]["x"]
    if any(chart["series"][0]["x"] != grid for _, chart in charts[1:]):
        raise ValueError("panels must share one observation grid")
    if pick is None:
        pick = len(grid) - 1
    validate_nonnegative_int(pick, "pick")
    if pick >= len(grid):
        raise ValueError("pick is outside the observation grid")

    cards = []
    for panel, chart in charts:
        y_axis = chart["axes"]["y"]
        heading = y_axis["label"] if not y_axis["unit"] else f'{y_axis["label"]}（{y_axis["unit"]}）'
        lines = _value_lines(chart["series"], pick, y_axis["unit"])
        body = _panels().observation_body(
            "checklist", title=panel["label"], heading=heading, lines=lines)
        card = {"id": panel["id"], "label": panel["label"], "body": body}
        if "tone" in panel:
            if not isinstance(panel["tone"], str) or not panel["tone"].strip():
                raise ValueError("tone must be nonempty text")
            card["tone"] = panel["tone"]
        for span_key, limit in (("col_span", columns or 6), ("row_span", 3)):
            if span_key not in panel:
                continue
            validate_nonnegative_int(panel[span_key], span_key)
            if panel[span_key] < 1 or panel[span_key] > limit:
                raise ValueError(f"{span_key} out of range")
            card[span_key] = panel[span_key]
        cards.append(card)

    record = {"title": title, "cards": cards}
    if columns is not None:
        record["columns"] = columns
    if narrow is not None:
        record["narrow"] = {"columns": narrow}
    return [{"bento": record}]


def layout_compare_records(cases: dict, *, title: str, panels, column_columns: int | None = None,
                           narrow: int | None = None, column_label: str = "カラム",
                           list_label: str = "リスト", **options) -> list:
    """Both column and list bentos as still records instead of a morphing view toggle.

    Emits two ``bento`` records: a multi-column board and a single-column list.
    Labels stay in the titles; nothing crossfades or stretches between layouts.
    ``column_columns`` defaults to ``min(len(panels), 6)`` (at least 2 when there
    are two or more panels).
    """
    if not isinstance(column_label, str) or not column_label.strip():
        raise ValueError("column_label must be nonempty text")
    if not isinstance(list_label, str) or not list_label.strip():
        raise ValueError("list_label must be nonempty text")
    if not isinstance(panels, (list, tuple)) or not 1 <= len(panels) <= 16:
        raise ValueError("bento needs 1 to 16 panels")
    if column_columns is None:
        column_columns = min(max(len(panels), 2 if len(panels) >= 2 else 1), 6)
    column = bento_records(
        cases, title=f"{title}（{column_label}）", panels=panels,
        columns=column_columns, narrow=narrow, **options)
    listed = bento_records(
        cases, title=f"{title}（{list_label}）", panels=panels, columns=1, **options)
    return [*column, *listed]


_CARD_LINE_TONES = frozenset({"plain", "warn", "tip"})
_CARD_BOARD_TONES = frozenset({"neutral", "accent", "info", "success", "warning", "danger"})
_CARD_FACT_SCALES = frozenset({"text", "ordinal"})


def _text_field(value, *, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text")
    return value


def _optional_text(value, *, name: str) -> str | None:
    if value is None:
        return None
    return _text_field(value, name=name)


def _card_board_line(line) -> dict:
    if isinstance(line, str):
        return {"text": _text_field(line, name="card line")}
    if not isinstance(line, dict):
        raise ValueError("each card line must be text or a mapping")
    unknown = set(line) - {"text", "tone"}
    if unknown:
        raise ValueError(f"unknown card line fields: {sorted(unknown)}")
    if "text" not in line:
        raise ValueError("each card line needs text")
    record = {"text": _text_field(line["text"], name="card line")}
    tone = line.get("tone", "plain")
    if tone not in _CARD_LINE_TONES:
        raise ValueError("card line tone is not allowed")
    if tone != "plain":
        record["tone"] = tone
    return record


def _card_board_card(card: dict) -> dict:
    if not isinstance(card, dict):
        raise ValueError("each card must be a mapping")
    required = ("id", "title", "lines")
    if any(key not in card for key in required):
        raise ValueError("each card needs id, title and lines")
    unknown = set(card) - {"id", "title", "lines", "badge", "badge_tone", "href", "facts"}
    if unknown:
        raise ValueError(f"unknown card fields: {sorted(unknown)}")
    lines = card["lines"]
    if not isinstance(lines, (list, tuple)) or not 1 <= len(lines) <= 3:
        raise ValueError("each card needs 1 to 3 lines")
    record = {
        "id": _text_field(card["id"], name="card id"),
        "title": _text_field(card["title"], name="card title"),
        "lines": [_card_board_line(line) for line in lines],
    }
    if "badge" in card:
        record["badge"] = _text_field(card["badge"], name="badge")
    if "badge_tone" in card:
        tone = card["badge_tone"]
        if tone not in _CARD_BOARD_TONES:
            raise ValueError("badge_tone is not allowed")
        record["badge_tone"] = tone
    if "href" in card:
        href = _text_field(card["href"], name="href")
        if not href.startswith("https://"):
            raise ValueError("card href must be absolute HTTPS")
        record["href"] = href
    if "facts" in card:
        facts = card["facts"]
        if not isinstance(facts, dict) or not facts:
            raise ValueError("card facts must be a nonempty mapping")
        for key, value in facts.items():
            _text_field(key, name="fact key")
            if not isinstance(value, str) or not value.strip():
                raise ValueError("fact values must be nonempty text")
        record["facts"] = dict(facts)
    return record


def _card_board_legend(entries) -> list:
    if not isinstance(entries, (list, tuple)) or not 1 <= len(entries) <= 8:
        raise ValueError("legend needs 1 to 8 entries")
    keys = []
    records = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("each legend entry must be a mapping")
        required = ("key", "label", "tone", "mark")
        if any(field not in entry for field in required):
            raise ValueError("each legend entry needs key, label, tone and mark")
        unknown = set(entry) - set(required)
        if unknown:
            raise ValueError(f"unknown legend fields: {sorted(unknown)}")
        key = _text_field(entry["key"], name="legend key")
        if key in keys:
            raise ValueError("legend keys must be unique")
        keys.append(key)
        tone = entry["tone"]
        if tone not in _CARD_BOARD_TONES:
            raise ValueError("legend tone is not allowed")
        mark = entry["mark"]
        if not isinstance(mark, str) or not 1 <= len(mark) <= 2:
            raise ValueError("legend mark must be one or two characters")
        records.append({
            "key": key,
            "label": _text_field(entry["label"], name="legend label"),
            "tone": tone,
            "mark": mark,
        })
    return records


def _card_board_groups(groups, *, card_ids: set[str]) -> list:
    if not isinstance(groups, (list, tuple)) or not 1 <= len(groups) <= 16:
        raise ValueError("groups need 1 to 16 entries")
    seen = []
    records = []
    for group in groups:
        if not isinstance(group, dict):
            raise ValueError("each group must be a mapping")
        if set(group) != {"label", "ids"}:
            raise ValueError("each group needs only label and ids")
        ids = group["ids"]
        if not isinstance(ids, (list, tuple)) or not ids:
            raise ValueError("each group needs nonempty ids")
        ordered = []
        for card_id in ids:
            card_id = _text_field(card_id, name="group id")
            if card_id not in card_ids:
                raise ValueError(f"unknown group card id: {card_id}")
            if card_id in seen:
                raise ValueError("each card must belong to one group")
            seen.append(card_id)
            ordered.append(card_id)
        records.append({
            "label": _text_field(group["label"], name="group label"),
            "ids": ordered,
        })
    if set(seen) != card_ids:
        raise ValueError("every card must appear in exactly one group")
    return records


def _card_board_table(table: dict, *, cards: list[dict]) -> dict:
    if not isinstance(table, dict):
        raise ValueError("table must be a mapping")
    unknown = set(table) - {"title", "columns", "scale", "row_label"}
    if unknown:
        raise ValueError(f"unknown table fields: {sorted(unknown)}")
    if "columns" not in table:
        raise ValueError("table needs columns")
    columns = table["columns"]
    if not isinstance(columns, (list, tuple)) or not 1 <= len(columns) <= 6:
        raise ValueError("table needs 1 to 6 columns")
    keys = []
    column_records = []
    ordinal = False
    for column in columns:
        if not isinstance(column, dict):
            raise ValueError("each table column must be a mapping")
        if set(column) - {"key", "label", "scale"}:
            raise ValueError("unknown table column fields")
        if any(field not in column for field in ("key", "label", "scale")):
            raise ValueError("each table column needs key, label and scale")
        key = _text_field(column["key"], name="table column key")
        if key in keys:
            raise ValueError("table column keys must be unique")
        keys.append(key)
        scale = column["scale"]
        if scale not in _CARD_FACT_SCALES:
            raise ValueError("table column scale is not allowed")
        if scale == "ordinal":
            ordinal = True
        column_records.append({
            "key": key,
            "label": _text_field(column["label"], name="table column label"),
            "scale": scale,
        })
    record = {"columns": column_records}
    title = _optional_text(table.get("title"), name="table title")
    if title is not None:
        record["title"] = title
    row_label = _optional_text(table.get("row_label"), name="row_label")
    if row_label is not None:
        record["row_label"] = row_label
    levels = table.get("scale")
    if ordinal:
        if not isinstance(levels, (list, tuple)) or not 2 <= len(levels) <= 3:
            raise ValueError("ordinal table needs 2 or 3 scale levels")
        record["scale"] = [_text_field(level, name="scale level") for level in levels]
    elif levels is not None:
        raise ValueError("scale levels require an ordinal column")
    for card in cards:
        facts = card.get("facts")
        if not isinstance(facts, dict) or set(facts) != set(keys):
            raise ValueError("each card facts must match the table columns")
        for column in column_records:
            value = facts[column["key"]]
            if column["scale"] == "ordinal" and value not in record["scale"]:
                raise ValueError("ordinal fact must be one of the scale levels")
    return record


def card_board_records(*, title: str, cards, legend=None, groups=None, columns: int = 3,
                       layout: str = "grid", numbered: bool = True, tags=None,
                       caption: str | None = None, footer: str | None = None,
                       table=None) -> list:
    """Numbered categorized poster as ascii_artist ``card-board`` (no in-card tween).

    Keeps badge / legend / groups / optional quick-reference table as static chrome.
    Diagrams inside cards are omitted here — hosts may attach strip diagrams later;
    FFSS only packages observation text. Replaces an auto-zooming educational sheet.
    """
    title = _text_field(title, name="title")
    if type(numbered) is not bool:
        raise ValueError("numbered must be boolean")
    if layout not in ("grid", "rows"):
        raise ValueError("layout must be grid or rows")
    if not isinstance(cards, (list, tuple)) or not 1 <= len(cards) <= 16:
        raise ValueError("card-board needs 1 to 16 cards")
    packed = [_card_board_card(card) for card in cards]
    ids = [card["id"] for card in packed]
    if len(set(ids)) != len(ids):
        raise ValueError("card ids must be unique")
    record = {"title": title, "numbered": numbered, "layout": layout, "cards": packed}
    if layout == "grid":
        validate_nonnegative_int(columns, "columns")
        if not 1 <= columns <= 4:
            raise ValueError("columns must be 1 to 4")
        record["columns"] = columns
    elif columns != 3:
        raise ValueError("columns apply only to grid layout")
    caption = _optional_text(caption, name="caption")
    if caption is not None:
        record["caption"] = caption
    footer = _optional_text(footer, name="footer")
    if footer is not None:
        record["footer"] = footer
    if tags is not None:
        if not isinstance(tags, (list, tuple)) or not 1 <= len(tags) <= 8:
            raise ValueError("tags need 1 to 8 entries")
        record["tags"] = [_text_field(tag, name="tag") for tag in tags]
    if legend is not None:
        record["legend"] = _card_board_legend(legend)
    if groups is not None:
        record["groups"] = _card_board_groups(groups, card_ids=set(ids))
        order = [card_id for group in record["groups"] for card_id in group["ids"]]
        by_id = {card["id"]: card for card in packed}
        record["cards"] = [by_id[card_id] for card_id in order]
    if table is not None:
        record["table"] = _card_board_table(table, cards=record["cards"])
    return [{"card-board": record}]


def card_board_layout_compare_records(*, title: str, cards, grid_columns: int = 3,
                                      grid_label: str = "格子", rows_label: str = "行",
                                      **options) -> list:
    """Both grid and rows card-boards as still records instead of a morphing layout.

    Emits two ``card-board`` records with the same cards, legend and groups.
    """
    grid_label = _text_field(grid_label, name="grid_label")
    rows_label = _text_field(rows_label, name="rows_label")
    grid = card_board_records(
        title=f"{title}（{grid_label}）", cards=cards, columns=grid_columns,
        layout="grid", **options)
    rows = card_board_records(
        title=f"{title}（{rows_label}）", cards=cards, layout="rows", **options)
    return [*grid, *rows]


def case_card_board_records(cases: dict, *, title: str, pick: int | None = None,
                            columns: int = 3, numbered: bool = True,
                            badge: str | None = None, legend=None, groups=None,
                            layout: str = "grid", caption: str | None = None,
                            **options) -> list:
    """One observation instant as a numbered ``card-board`` (one card per case).

    Values come from ``timeline_chart`` at ``pick`` (default: last index). Optional
    shared ``badge`` labels the use case; category ``legend`` / ``groups`` stay
    static. No Ken Burns zoom or in-card diagram animation.
    """
    chart = timeline_chart(cases, **options)
    grid = chart["series"][0]["x"]
    if pick is None:
        pick = len(grid) - 1
    validate_nonnegative_int(pick, "pick")
    if pick >= len(grid):
        raise ValueError("pick is outside the observation grid")
    y_axis = chart["axes"]["y"]
    unit = y_axis["unit"]
    heading = y_axis["label"] if not unit else f'{y_axis["label"]}（{unit}）'
    cards = []
    for series in chart["series"]:
        name = series["name"]
        value = series["y"][pick]
        card = {
            "id": name,
            "title": name,
            "lines": [
                f"{heading}  {value} {unit}".rstrip(),
                f"計算ステップ {grid[pick]}",
            ],
        }
        if badge is not None:
            card["badge"] = _text_field(badge, name="badge")
        cards.append(card)
    return card_board_records(
        title=title, cards=cards, columns=columns, numbered=numbered,
        legend=legend, groups=groups, layout=layout, caption=caption,
    )


def card_board_group_records(*, title: str, cards, groups, columns: int = 3,
                             numbered: bool = True, legend=None,
                             caption: str | None = None, **options) -> list:
    """One still ``card-board`` per group instead of an animated category filter.

    Full-board ``groups`` stay available via ``card_board_records``; this helper
    emits separate posters so each category can be read without hiding the others.
    """
    board = card_board_records(
        title=title, cards=cards, groups=groups, columns=columns,
        numbered=numbered, legend=legend, caption=caption, **options)[0]["card-board"]
    by_id = {card["id"]: card for card in board["cards"]}
    shared = {key: board[key] for key in ("legend", "caption") if key in board}
    extras = {key: options[key] for key in ("tags", "footer", "table") if key in options}
    layout = board["layout"]
    records = []
    for group in board["groups"]:
        subset = [by_id[card_id] for card_id in group["ids"]]
        kwargs = dict(
            title=f'{title} — {group["label"]}', cards=subset, numbered=numbered,
            layout=layout, **shared, **extras)
        if layout == "grid":
            kwargs["columns"] = columns
        records.extend(card_board_records(**kwargs))
    return records


def _uniform_durations_ms(count: int, delay_ms: int) -> tuple[int, ...]:
    """Repeat one GIF-frame delay as still ``durations_ms`` metadata (no playback)."""
    validate_nonnegative_int(delay_ms, "delay_ms")
    if not 1 <= delay_ms <= 2**53 - 1:
        raise ValueError("delay_ms must be a positive safe integer")
    validate_nonnegative_int(count, "count")
    if count < 1:
        raise ValueError("at least one duration is required")
    if delay_ms * count > 2**53 - 1:
        raise ValueError("frame durations must have a safe total")
    return tuple(delay_ms for _ in range(count))


def transition_area_records(cases: dict, *, picks=None, count: int | None = None,
                            delay_ms: int = 180, tabs: bool = False, guide: bool = True,
                            body: str = "terminal", **options) -> list:
    """Timeline chart and GIF-timed stills for one shared display area.

    Returns ``[{"multi-series": chart}, {"frames": ...}]``. The chart is the
    timeline form; the frames reuse the same keyframes with ``durations_ms`` set
    to ``delay_ms`` each (GIF frame delay as static metadata — nothing autoplays).
    Hosts that keep one viewport switch between the two records; FFSS does not
    emit ``gif-series`` or a morph between forms.
    """
    if type(tabs) is not bool or type(guide) is not bool:
        raise ValueError("tabs and guide must be boolean")
    if tabs and guide:
        raise ValueError("tabs and guide cannot both be set")
    if not tabs and not guide:
        raise ValueError("transition area frames need tabs or guide")
    chart = timeline_chart(cases, **options)
    indices = _keyframe_indices(len(chart["series"][0]["x"]), picks, count)
    frames = _chart_frames(
        chart, picks=indices, tabs=tabs, guide=guide, body=body,
        durations_ms=_uniform_durations_ms(len(indices), delay_ms))
    return [{"multi-series": chart}, frames[0]]


def state_transition_area_records(states: dict, *, title: str, unit: str = "",
                                  delay_ms: int = 180, tabs: bool = False,
                                  guide: bool = True, numbered: bool | None = None,
                                  body: str = "checklist") -> list:
    """Named states in one frames viewport: ordered labels plus GIF delay metadata.

    One ``frames`` record is the shared display area. ``guide`` / ``tabs`` walk the
    timeline of states; ``durations_ms`` corresponds to GIF frame timing without a
    second animated lane or crossfade.
    """
    if type(tabs) is not bool or type(guide) is not bool:
        raise ValueError("tabs and guide must be boolean")
    if tabs and guide:
        raise ValueError("tabs and guide cannot both be set")
    if not tabs and not guide:
        raise ValueError("transition area frames need tabs or guide")
    if not isinstance(states, dict) or not 2 <= len(states) <= 8:
        raise ValueError("still frames need 2 to 8 named states")
    return state_frames_records(
        states, title=title, unit=unit, tabs=tabs, guide=guide, numbered=numbered,
        body=body, durations_ms=_uniform_durations_ms(len(states), delay_ms))


_COMPARE_TONES = frozenset({"neutral", "accent", "info", "success", "warning", "danger"})


def _compare_side(side: dict, *, unit: str) -> dict:
    """Package one ascii_artist compare side from a label + finite metrics."""
    if not isinstance(side, dict):
        raise ValueError("each compare side must be a mapping")
    required = ("label", "metrics")
    if any(key not in side for key in required):
        raise ValueError("each compare side needs label and metrics")
    unknown = set(side) - {"label", "metrics", "tone", "verdict"}
    if unknown:
        raise ValueError(f"unknown compare side fields: {sorted(unknown)}")
    label = side["label"]
    if not isinstance(label, str) or not label.strip():
        raise ValueError("compare side labels must be nonempty text")
    metrics = side["metrics"]
    if not isinstance(metrics, dict) or not 1 <= len(metrics) <= 8:
        raise ValueError("each compare side needs 1 to 8 metrics")
    if any(not isinstance(key, str) or not key.strip() for key in metrics):
        raise ValueError("metric names must be nonempty text")
    lines = []
    for key, value in metrics.items():
        validate_finite(value, key)
        lines.append(f"{key}  {value} {unit}".rstrip())
    record = {
        "label": label,
        "body": _panels().observation_body("checklist", title=label, heading=label, lines=lines),
    }
    if "tone" in side:
        tone = side["tone"]
        if tone not in _COMPARE_TONES:
            raise ValueError("compare tone is not allowed")
        record["tone"] = tone
    if "verdict" in side:
        verdict = side["verdict"]
        if not isinstance(verdict, str) or not verdict.strip():
            raise ValueError("verdict must be nonempty text")
        record["verdict"] = verdict
    return record


def compare_records(*, title: str, left: dict, right: dict, caption: str | None = None,
                    unit: str = "") -> list:
    """Two-sided still comparison (ascii_artist ``compare``) instead of a swipe duel.

    Each side is ``{"label", "metrics"}`` plus optional ``tone`` and ``verdict``.
    ``metrics`` maps a nonempty name to a finite number; shared ``unit`` suffixes
    the checklist lines. Both sides stay visible — no Motion/Anime crossfade.
    """
    if not isinstance(title, str) or not title.strip():
        raise ValueError("title must be nonempty text")
    if not isinstance(unit, str):
        raise ValueError("unit must be text")
    record = {"title": title, "sides": [_compare_side(left, unit=unit), _compare_side(right, unit=unit)]}
    if caption is not None:
        if not isinstance(caption, str) or not caption.strip():
            raise ValueError("caption must be nonempty text")
        record["caption"] = caption
    return [{"compare": record}]


def case_compare_records(cases: dict, *, title: str, left: str, right: str,
                         pick: int | None = None, caption: str | None = None,
                         left_tone: str | None = None, right_tone: str | None = None,
                         left_verdict: str | None = None, right_verdict: str | None = None,
                         **options) -> list:
    """Compare two named cases at one shared observation index as a ``compare`` record.

    Values come from ``timeline_chart`` at ``pick`` (default: last index). Optional
    tones and verdicts are still metadata for ascii_artist — nothing animates.
    """
    if not isinstance(left, str) or not left.strip() or left not in cases:
        raise ValueError("left must name a case")
    if not isinstance(right, str) or not right.strip() or right not in cases:
        raise ValueError("right must name a case")
    if left == right:
        raise ValueError("left and right must differ")
    chart = timeline_chart(cases, **options)
    grid = chart["series"][0]["x"]
    if pick is None:
        pick = len(grid) - 1
    validate_nonnegative_int(pick, "pick")
    if pick >= len(grid):
        raise ValueError("pick is outside the observation grid")
    by_name = {series["name"]: series["y"][pick] for series in chart["series"]}
    y_label = chart["axes"]["y"]["label"]
    unit = chart["axes"]["y"]["unit"]

    def side(name: str, tone: str | None, verdict: str | None) -> dict:
        payload = {"label": name, "metrics": {y_label: by_name[name]}}
        if tone is not None:
            payload["tone"] = tone
        if verdict is not None:
            payload["verdict"] = verdict
        return payload

    return compare_records(
        title=title, caption=caption, unit=unit,
        left=side(left, left_tone, left_verdict),
        right=side(right, right_tone, right_verdict),
    )


def guide_views(cases: dict, *, picks=None, tabs: bool = False, guide: bool | None = None,
                body: str = "checklist", durations_ms=None, **options) -> dict:
    """Validate once, then use the same raw observations in the plot, table and guide.

    ``tabs`` and ``guide`` select still-frame chrome (mutually exclusive; default
    is the hand-stepped guide). Passing ``tabs=True`` turns the guide off unless
    ``guide`` is set explicitly. ``body`` and ``durations_ms`` pass through as
    static metadata — nothing autoplays.
    """
    if type(tabs) is not bool:
        raise ValueError("tabs must be boolean")
    if guide is None:
        guide = not tabs
    elif type(guide) is not bool:
        raise ValueError("guide must be boolean")
    chart = timeline_chart(cases, **options)
    series = chart["series"]
    grid = series[0]["x"]
    n = len(grid)
    if picks is None:
        picks = sorted(sample_indices(n - 1, 6))
    frames = _chart_frames(chart, picks=picks, tabs=tabs, guide=guide, body=body,
                           durations_ms=durations_ms)[0]
    indices = sorted(sample_indices(n - 1, 81).union(picks))
    points = [{**s, "mode": "markers", **{a: [s[a][i] for i in indices] for a in ("x", "y")}}
              for s in series]
    rows = [(grid[i], *(s["y"][i] for s in series)) for i in picks]
    return {"chart": {**chart, "series": points}, "total": n, "frames": frames, "rows": rows}



def replace_tag(source: str, tag: str, body: str) -> str:
    """Replace the text between ``<!-- tag -->`` and ``<!-- /tag -->`` (each exactly once) with ``body``."""
    start, end = f"<!-- {tag} -->", f"<!-- /{tag} -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    return f"{before}{start}\n{body}\n{end}{after}"


def replace_rows(source: str, tag: str, rows) -> str:
    """Replace a ``<!-- tag -->`` table's body with ``rows``, keeping its header and separator lines."""
    table = source.split(f"<!-- {tag} -->")[1].split(f"<!-- /{tag} -->")[0]
    return replace_tag(source, tag, "\n".join([*table.strip().splitlines()[:2], *rows]))


def display_error(value: float) -> str:
    """Avoid publishing platform-specific roundoff below 1e-12 as significant digits."""
    return "`< 1e-12`" if 0 <= value < 1e-12 else f"{value:.3e}"


def errors_report(source: str, rows) -> str:
    """📋 The published ``<!-- errors -->`` block as a 検査 | 値 table of ``rows`` (``| label | value |``).

    Absolute-value bars inside a label are written ``\\|``, so they do not split the cell."""
    cells = (row[2:-2].rsplit(" | ", 1) for row in rows)
    body = (f"| {label.replace('|', r'\|')} | {value} |" for label, value in cells)
    return replace_tag(source, "errors", "\n".join(["| 検査 | 値 |\n|:---|---:|", *body]))


def toon_fence(toon, record) -> str:
    return f"```toon\n{toon.dumps(record)}\n```"


def still_projection(text: str, blocks, *, toon, lead=(), tail=()) -> str:
    """🖼 ``text`` + the 静止投影 section: ``lead`` lines, one ``### title`` per (title, records) block with its
    records as ```toon fences, then ``tail`` lines. ``toon`` is the caller's codec (Portfolio's for exports)."""
    parts = [text, "## 静止投影（アニメーションなし）\n", *lead]
    for title, records in blocks:
        parts.append(f"### {title}\n")
        parts.extend(toon_fence(toon, record) for record in records)
        parts.append("")
    parts.extend(tail)
    return "\n".join(parts).rstrip() + "\n"


def rich_doc_main(doc: Path, build, description: str | None, argv: list[str] | None = None) -> int:
    """🖨 A doc script's CLI: ``--rich-markdown`` prints ``build()``; otherwise it is written to ``doc``."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--rich-markdown", action="store_true",
                        help="Write the canonical Markdown+TOON to stdout instead of the document")
    args = parser.parse_args(argv)
    document = build()
    if args.rich_markdown:
        print(document, end="")
    else:
        doc.write_text(document, encoding="utf-8")
    return 0


def template_doc_main(doc: Path, init_doc, build_rich, description: str | None,
                      *, update_doc=None, argv: list[str] | None = None, stdout_modes=None) -> int:
    """🖨 A template-based doc script's CLI: ``--init`` writes ``init_doc()``,
    ``--rich-markdown`` prints ``build_rich()``, otherwise updates ``doc``.
    Optional named stdout modes share the same mutually exclusive parser and never rewrite the document."""
    parser = argparse.ArgumentParser(description=description)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Write Markdown+TOON to stdout")
    mode.add_argument("--init", action="store_true", help="Write the base Markdown template")
    outputs = stdout_modes or {}
    for flag, (_, help_text) in outputs.items():
        mode.add_argument(flag, action="store_true", help=help_text)
    args = parser.parse_args(argv)
    for flag, (emit, _) in outputs.items():
        if getattr(args, flag.removeprefix("--").replace("-", "_")):
            print(emit(), end="")
            return 0
    if args.init or not doc.exists():
        doc.write_text(init_doc(), encoding="utf-8")
    if args.rich_markdown:
        print(build_rich(), end="")
        return 0
    doc.write_text(
        init_doc() if update_doc is None else update_doc(doc.read_text(encoding="utf-8")),
        encoding="utf-8",
    )
    return 0
