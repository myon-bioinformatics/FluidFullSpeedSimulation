"""FFSS observation sources, axis semantics and trial selection. No Markdown or graphics."""

from fluidlib import guide_tables

# 📜 fluidlib/guide_tables.toon: quantity, unit and (legend, run, field[, spatial cell or component]).
MEASUREMENTS = guide_tables()["measurements"]

AXES = guide_tables()["axes"]  # 📜 fluidlib/guide_tables.toon


def observations(key):
    import ffss as ff

    if key == "E33":
        return {"paired": ff.csf_network((1.0, 0.0), steady=True).run(1440)["series"]}
    result = ff.run_experiment(key)
    if not result["ok"]:
        raise ValueError(f"{key} failed its experiment checks")

    if key == "E14":
        return {"summary": [result["summary"][f"q{q:.1e}"] for q in result["params"]["flows"]]}
    if key == "E17":
        return {"summary": [{"scale": k, **result["summary"][f"x{k:g}"]}
                            for k in sorted((1.0, *result["params"]["scales"]))]}
    return result["runs"]


def series_inputs(key, runs):
    """Project recorded scalar or spatial values without interpolation or reordering."""
    label, unit, sources = MEASUREMENTS[key]
    x, axis, x_unit = AXES.get(key, ("t", "経過時間", "s"))
    cases = {}
    for name, run, field, *component in sources:
        rows = []
        for row in runs[run]:
            value = row[field]
            if component:
                value = value[component[0]]
            rows.append({x: row[x], "value": value})
        cases[name] = rows

    options = dict(x=x, x_label=axis, x_unit=x_unit, y="value", label=label, unit=unit)
    return cases, options
