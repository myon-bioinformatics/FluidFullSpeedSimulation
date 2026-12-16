"""Project existing observation rows into portable rich-Markdown figure records.

DRAgoWing gets multi-series chart arguments; ascii_artist gets terminal, frames
and bento payloads. No gif-series or animation engines live here.
"""

from fluidlib.simulation_inputs import sample_indices, validate_finite, validate_nonnegative_int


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


def _frame_chrome(*, tabs: bool, guide: bool, numbered: bool | None) -> tuple[bool, dict]:
    """Shared still-frame chrome: tabs and guide are mutually exclusive."""
    if type(tabs) is not bool or type(guide) is not bool:
        raise ValueError("tabs and guide must be boolean")
    if tabs and guide:
        raise ValueError("tabs and guide cannot both be set")
    if numbered is None:
        numbered = not tabs and not guide
    elif type(numbered) is not bool:
        raise ValueError("numbered must be boolean")
    chrome = {"numbered": numbered}
    if tabs:
        chrome["tabs"] = True
    if guide:
        chrome["guide"] = True
    return numbered, chrome


def _value_lines(series: list, index: int, unit: str) -> list[str]:
    return [f'{s["name"]}  {s["y"][index]} {unit}'.rstrip() for s in series]


def _observation_body(kind: str, *, title: str, heading: str, lines: list[str]) -> dict:
    """One ascii_artist frame/card body. Terminal or checklist; never a tween."""
    if kind == "terminal":
        return {"terminal": {"title": title, "frames": [{"label": heading, "lines": lines}]}}
    if kind == "checklist":
        return {"checklist": {"sections": [
            {"heading": heading, "items": [{"label": line, "state": "info"} for line in lines]},
        ]}}
    raise ValueError("body must be terminal or checklist")


def _attach_durations(panels: list, durations_ms) -> None:
    """Optional authored frame timing. Stored as data; nothing autoplays."""
    if durations_ms is None:
        return
    if not isinstance(durations_ms, (list, tuple)) or len(durations_ms) != len(panels):
        raise ValueError("durations_ms must match the number of still frames")
    for panel, duration in zip(panels, durations_ms, strict=True):
        validate_nonnegative_int(duration, "durations_ms")
        if duration == 0:
            raise ValueError("durations_ms must be positive")
        panel["duration_ms"] = duration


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
    _, chrome = _frame_chrome(tabs=tabs, guide=guide, numbered=numbered)
    if body not in ("terminal", "checklist"):
        raise ValueError("body must be terminal or checklist")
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
        panel = {"label": label, **_observation_body(
            body, title=chart["title"], heading=heading, lines=lines)}
        panels.append(panel)
    _attach_durations(panels, durations_ms)
    return [{"frames": {"title": chart["title"], **chrome, "frames": panels}}]


def state_frames_records(states: dict, *, title: str, unit: str = "",
                         tabs: bool = False, guide: bool = False,
                         numbered: bool | None = None, body: str = "checklist",
                         durations_ms=None) -> list:
    """Show discrete named states as still frames instead of an opacity crossfade.

    ``states`` maps a state label to a nonempty mapping of metric name → finite
    number. Both (or all) states stay visible as panels; there is no mid-tween
    text snap. Body is ``checklist`` (default) or ``terminal``.
    """
    _, chrome = _frame_chrome(tabs=tabs, guide=guide, numbered=numbered)
    if body not in ("terminal", "checklist"):
        raise ValueError("body must be terminal or checklist")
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
        panels.append({"label": name, **_observation_body(
            body, title=title, heading=name, lines=lines)})
    _attach_durations(panels, durations_ms)
    return [{"frames": {"title": title, **chrome, "frames": panels}}]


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
        body = _observation_body(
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


def guide_views(cases: dict, *, picks=None, **options) -> dict:
    """Validate once, then use the same raw observations in the plot, table and guide."""
    chart = timeline_chart(cases, **options)
    series = chart["series"]
    grid = series[0]["x"]
    n = len(grid)
    if picks is None:
        picks = sorted(sample_indices(n - 1, 6))
    frames = _chart_frames(chart, picks=picks, guide=True, body="checklist")[0]
    indices = sorted(sample_indices(n - 1, 81).union(picks))
    points = [{**s, "mode": "markers", **{a: [s[a][i] for i in indices] for a in ("x", "y")}}
              for s in series]
    rows = [(grid[i], *(s["y"][i] for s in series)) for i in picks]
    return {"chart": {**chart, "series": points}, "total": n, "frames": frames, "rows": rows}
