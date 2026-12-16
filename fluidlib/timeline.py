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
