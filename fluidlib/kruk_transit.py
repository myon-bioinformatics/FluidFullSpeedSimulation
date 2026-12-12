"""Reproduce the E35 kidney DCE-MRI comparison on the published KRUK curves."""

import csv
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO, TextIOWrapper
from itertools import product
from math import ceil, cos, exp, floor, isfinite, log1p, radians, sqrt, sumprod
from pathlib import Path
from statistics import mean, median
from zipfile import ZipFile

from fluidlib.simulation_inputs import validate_nonnegative_int
from fluidlib.transit_response import simulate_transit_response


KRUK_SHA256 = "6e1941aff5deb3b923e9d9949fc5fa389fbe1bf6b14e6cd58d4f98afdb7d386b"
KRUK_DOI = "10.5281/zenodo.20364938"
DT_S = 0.1


def _read_curves(path):
    payload = Path(path).read_bytes()
    if sha256(payload).hexdigest() != KRUK_SHA256:
        raise ValueError(f"expected the versioned KRUK.dmr.zip from {KRUK_DOI} (SHA-256 mismatch)")
    settings, traces = defaultdict(dict), defaultdict(dict)
    with ZipFile(BytesIO(payload)) as archive:
        with archive.open("pars.csv") as stream:
            for row in csv.DictReader(TextIOWrapper(stream, encoding="utf-8")):
                settings[row["subject"], row["study"]][row["parameter"]] = row["value"]
        with archive.open("rois.csv") as stream:
            subjects, visits, labels, *rows = csv.reader(TextIOWrapper(stream, encoding="utf-8"))
            for (subject, visit, label), values in zip(zip(subjects, visits, labels), zip(*rows)):
                traces[subject, visit][label] = values
    return settings, traces


def _spgr_change(signal, n0, tr, flip_cos, t1):
    baseline = mean(signal[:n0])
    if baseline <= 0.0:
        raise ValueError("nonpositive baseline")
    decay = exp(-tr / t1)
    scale = (1.0 - decay) / (baseline * (1.0 - flip_cos * decay))
    scaled = [scale * value for value in signal]
    if any(not 0.0 < value < 1.0 for value in scaled):
        raise ValueError("SPGR inversion outside signal range")
    return [(log1p(-flip_cos * value) - log1p(-value)) / tr - 1.0 / t1 for value in scaled]


def _prepare(path):
    settings, traces = _read_curves(path)
    subjects = sorted(
        (subject for subject, visit in traces if visit == "pre"),
        key=lambda subject: sha256(f"E35-KRUK-{subject}".encode()).digest(),
    )
    development = set(subjects[:round(0.7 * len(subjects))])
    prepared, excluded = [], Counter()
    for subject in subjects:
        par, roi = settings[subject, "pre"], traces[subject, "pre"]
        indices = [index for index, value in enumerate(roi["time"]) if value]
        time = [float(roi["time"][index]) for index in indices]
        time = [value - time[0] for value in time]
        n0 = int(par["n0"])
        field = float(par["field_strength"])
        tr = float(par["TR"])
        cosine = cos(radians(float(par["FA"])))
        t1_blood = {1.0: 1.378, 3.0: 1.0 / (0.52 * 0.45 + 0.38)}[field]
        try:
            arterial = _spgr_change([float(roi["aorta"][i]) for i in indices], n0, tr, cosine, t1_blood)
            peak = max(arterial[n0:])
            if peak <= 0.0:
                raise ValueError("nonpositive peak")
        except ValueError as error:
            excluded[f"arterial: {error}"] += 2
            continue
        arterial = [0.0] * n0 + [max(0.0, value / peak) for value in arterial[n0:]]
        kidneys = {}
        for side in ("LK", "RK"):
            t1 = float(par.get(f"{side} T1") or {1.0: 1.017, 3.0: 1.542}[field])
            try:
                tissue = _spgr_change([float(roi[side][i]) for i in indices], n0, tr, cosine, t1)
                peak = max(tissue[n0:])
                if peak <= 0.0:
                    raise ValueError("nonpositive peak")
            except ValueError as error:
                excluded[f"tissue: {error}"] += 1
                continue
            kidneys[side] = [value / peak for value in tissue]
        if kidneys:
            prepared.append((subject, subject in development, time, arterial, kidneys, n0))
    return prepared, dict(excluded)


def _retention(means, delays, steps, dt):
    response = simulate_transit_response(
        means, delays_s=delays, steps=steps, duration_s=steps * dt, sample_count=steps + 1,
    )
    if response["conservation_error_q"]:
        raise ValueError("E35 passage did not conserve the tracer")
    retained = [1.0 - row["outlet_fraction"] for row in response["samples"]]
    if not any(response["mixing_times_s"]):
        # The midpoint value at the jump gives the correct area on both sides.
        index = round(sum(response["transport_delays_s"]) / dt)
        if 0 < index < len(retained):
            retained[index] = 0.5
    return retained


def _designs(wright_means):
    main = {"mixed": (1, (0.0, 0.0)), "half_delay": (1, (0.5, 0.5)),
            "fixed_delay": (1, (1.0, 1.0)), "half_delay_tanks_2": (2, (0.5, 0.5)),
            **{f"tanks_{n}": (n, (0.0, 0.0)) for n in (2, 4, 8)}}
    grid = {f"delay_{a:g}_{b:g}": (1, (a, b))
            for a, b in product((0.0, 0.25, 0.5, 0.75, 0.875), repeat=2)}
    trial = {**main, "plasma_half_delay": (1, (0.5, 0.0))}
    return (("wright", wright_means, main, grid), ("plasma_12s", (12.0, wright_means[1]), trial, {}))


def _regional_stages(mean_time, tanks, share, dt):
    if share == 1.0:
        return [mean_time], [mean_time]
    delay = round(mean_time * share / dt) * dt
    residence = (mean_time - delay) / tanks
    return [residence] * (tanks - 1) + [mean_time - (tanks - 1) * residence], [0.0] * (tanks - 1) + [delay]


def _kernels(designs, steps, dt):
    plasma, kidney = {}, {}
    for _, (a, b), main, grid in designs:
        for tanks, (plasma_delay, tubular_delay) in (main | grid).values():
            p = a, tanks, plasma_delay
            path = a, b, tanks, plasma_delay, tubular_delay
            vascular_means, vascular_delays = _regional_stages(a, tanks, plasma_delay, dt)
            if p not in plasma:
                plasma[p] = _retention(vascular_means, vascular_delays, steps, dt)
            if path not in kidney:
                tubular_means, tubular_delays = _regional_stages(b, tanks, tubular_delay, dt)
                combined = _retention(
                    vascular_means + tubular_means, vascular_delays + tubular_delays, steps, dt,
                )
                # Tubular stock is the fraction still in the path minus plasma stock.
                kidney[path] = [max(0.0, whole - blood) for whole, blood in zip(combined, plasma[p])]
    return plasma, kidney


def _convolved_at_times(history, kernel, at, arterial, dt, initial_stock):
    # Only the grid points that bracket measured times are needed.
    response = {i: sumprod(prefix, kernel[:i+1]) for i, prefix in history.items()}
    # Pre-bolus arterial input is zero. Correct the trapezoid endpoint A(t) K(0).
    return [
        max(0.0, dt * ((1.0 - weight) * response[i] + weight * response[i+1]
                       - 0.5 * value * initial_stock))
        for (i, weight), value in zip(at, arterial)
    ]


def _fit_gains(x, z, y, train):
    x, z, y = ([series[i] for i in train] for series in (x, z, y))
    xx, zz, xz = sumprod(x, x), sumprod(z, z), sumprod(x, z)
    xy, zy = sumprod(x, y), sumprod(z, y)
    det = xx * zz - xz * xz
    if det > 1e-12 * xx * zz:
        a, b = (xy * zz - zy * xz) / det, (zy * xx - xy * xz) / det
        if a >= 0.0 and b >= 0.0:
            return a, b
    a = max(0.0, xy / xx) if xx else 0.0
    b = max(0.0, zy / zz) if zz else 0.0
    return (a, 0.0) if a * xy >= b * zy else (0.0, b)


def _scores(records, designs, steps, dt, sample_count):
    plasma, kidney = _kernels(designs, steps, dt)
    rows, plots = defaultdict(list), defaultdict(list)
    for subject, development, t, arterial, tissue, n0 in records:
        lower = [min(floor(value / dt), steps - 1) for value in t]
        at = [(i, value / dt - i) for i, value in zip(lower, t)]
        source = []
        for index in range(steps + 1):
            time = index * dt
            right = bisect_right(t, time)
            if right == len(t):
                source.append(arterial[-1] if time == t[-1] else 0.0)
            else:
                weight = (time - t[right - 1]) / (t[right] - t[right - 1])
                source.append((1.0 - weight) * arterial[right - 1] + weight * arterial[right])
        source.reverse()
        needed = {index for i, _ in at for index in (i, i+1)}
        history = {i: source[steps-i:] for i in needed}
        vascular = {
            key: _convolved_at_times(history, v, at, arterial, dt, 1.0)
            for key, v in plasma.items()
        }
        tubes = {}
        train = [i for i in range(n0, len(t)) if (i - n0) % 3 != 1]
        test = [i for i in range(n0, len(t)) if (i - n0) % 3 == 1]
        early = [i for i in test if t[i] <= t[n0] + 60.0]
        for group, (a, b), main, grid in designs:
            for variant, (count, (p, q)) in (main | grid).items():
                path = a, b, count, p, q
                if path not in tubes:
                    tubes[path] = _convolved_at_times(history, kidney[path], at, arterial, dt, 0.0)
                x, z = vascular[a, count, p], tubes[path]
                name = group, variant
                for side, y in tissue.items():
                    alpha, beta = _fit_gains(x, z, y, train)
                    predicted = [alpha * u + beta * v for u, v in zip(x, z)]
                    errors = [(v - w) ** 2 for v, w in zip(predicted, y)]
                    rows[name].append((subject, development, sqrt(mean(errors[i] for i in test)) * 100.0,
                                       sqrt(mean(errors[i] for i in early)) * 100.0))
                    if variant in main and not development and sample_count and len(plots[name]) < sample_count:
                        plots[name].extend(
                            {"curve": len(rows[name]), "side": side, "t": t[i],
                             "observed": y[i], "predicted": predicted[i]} for i in test
                        )
    return rows, {f"{group}:{variant}": series[:sample_count] for (group, variant), series in plots.items()}


def compare_kruk_transit(path, wright_means, *, sample_count):
    """Compare passive transit shapes with fixed regional means on the same curves."""
    sample_count = validate_nonnegative_int(sample_count, "sample_count")
    records, excluded = _prepare(path)
    designs = _designs(wright_means)
    steps = ceil(max(t[-1] for _, _, t, *_ in records) / DT_S)
    rows, plots = _scores(records, designs, steps, DT_S, sample_count)
    groups = {}
    for group, means, main, grid in designs:
        models = {}
        baseline = [row[-2] for row in rows[group, "mixed"] if not row[1]]
        for name, (tanks, shares) in main.items():
            dev = [row[-2] for row in rows[group, name] if row[1]]
            test = [row for row in rows[group, name] if not row[1]]
            paired = defaultdict(list)
            for (subject, _, score, _), mixed in zip(test, baseline, strict=True):
                paired[subject].append(mixed - score)
            models[name] = {
                "tanks_per_region": 0 if name == "fixed_delay" else tanks, "delay_shares": list(shares),
                "development_nrmse_pct": median(dev), "heldout_nrmse_pct": median(row[-2] for row in test),
                "heldout_first60_nrmse_pct": median(row[-1] for row in test),
                "heldout_curves": len(test),
                "paired_improvement_pp": median(median(values) for values in paired.values()),
            }
        grid_scores = {
            key: median(row[-2] for row in rows[group, key] if row[1]) for key in grid
        }
        groups[group] = {"mean_times_s": means, "models": models}
        if grid_scores:
            selected = min(grid_scores, key=grid_scores.__getitem__)
            groups[group]["development_delay_grid"] = grid_scores
            groups[group]["selected_delay_grid_fit"] = {
                "delay_shares": list(grid[selected][1]),
                "heldout_nrmse_pct": median(row[-2] for row in rows[group, selected] if not row[1]),
            }
    cohort = {
        "development_subjects": sum(dev for _, dev, *_ in records),
        "heldout_subjects": sum(not dev for _, dev, *_ in records),
        "development_curves": sum(len(k) for _, dev, _, _, k, _ in records if dev),
        "heldout_curves": sum(len(k) for _, dev, _, _, k, _ in records if not dev),
        "excluded_curves": excluded,
    }
    valid = all(
        model["heldout_curves"] == cohort["heldout_curves"]
        and isfinite(model["heldout_nrmse_pct"]) and isfinite(model["heldout_first60_nrmse_pct"])
        for group in groups.values() for model in group["models"].values()
    )
    return {
        "params": {"dataset_doi": KRUK_DOI, "dataset_sha256": KRUK_SHA256, "numerical_step_s": DT_S},
        "summary": {"cohort": cohort, "groups": groups}, "runs": plots,
        "checks": [{
            "id": "kruk:shared-evaluation", "icon": "📐", "ok": valid,
            "value": cohort["heldout_curves"], "expected": None, "tol": None, "delta": None,
            "note": "同じ留保腎曲線・時刻で有限な誤差を比較",
        }],
    }
