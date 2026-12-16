"""Project existing observation rows into DRAgoWing multi-series arguments."""

from fluidlib.simulation_inputs import validate_finite, validate_nonnegative_int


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
    if count == length:
        return tuple(range(length))
    last = count - 1
    return tuple((i * (length - 1) + last // 2) // last for i in range(count))


def still_frames_records(cases: dict, *, picks=None, count: int | None = None,
                         tabs: bool = False, guide: bool = False,
                         numbered: bool | None = None, **options) -> list:
    """Portable rich-Markdown still frames that replace tween/selection animation.

    Returns ``[{"frames": {...}}]`` for ascii_artist's ``frames`` kind (2–8 panels).
    Optional ``tabs`` marks one active label without Motion/Anime transitions;
    ``guide`` uses native radios for hand-stepped walkthroughs. No Remotion,
    Lottie, ``gif-series`` or property tween: panels are static side-by-side
    stills (or a guide), each carrying a one-screen ``terminal`` of the values.
    """
    if type(tabs) is not bool or type(guide) is not bool:
        raise ValueError("tabs and guide must be boolean")
    if tabs and guide:
        raise ValueError("tabs and guide cannot both be set")
    if numbered is None:
        numbered = not tabs and not guide
    elif type(numbered) is not bool:
        raise ValueError("numbered must be boolean")
    chart = timeline_chart(cases, **options)
    x_axis, y_axis = chart["axes"]["x"], chart["axes"]["y"]
    series = chart["series"]
    indices = _keyframe_indices(len(series[0]["x"]), picks, count)
    panels = []
    for index in indices:
        t = series[0]["x"][index]
        label = f'{t} {x_axis["unit"]}'.rstrip() if tabs or guide else (
            f'{x_axis["label"]} {t} {x_axis["unit"]}'.rstrip())
        lines = [f'{s["name"]}  {s["y"][index]} {y_axis["unit"]}'.rstrip() for s in series]
        panels.append({
            "label": label,
            "terminal": {
                "title": chart["title"],
                "frames": [{"label": f'{x_axis["label"]} {t} {x_axis["unit"]}'.rstrip(),
                            "lines": lines}],
            },
        })
    record = {"title": chart["title"], "numbered": numbered, "frames": panels}
    if tabs:
        record["tabs"] = True
    if guide:
        record["guide"] = True
    return [{"frames": record}]
