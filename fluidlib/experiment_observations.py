"""FFSS observation sources, axis semantics and trial selection. No Markdown or graphics."""

# Quantity, unit and (legend, run, field[, spatial cell or component]).
MEASUREMENTS = {
    "E01": ("水位", "m",
            [["注水", "fill", "h:tank"]]),
    "E02": ("水位", "m",
            [["水", "water:pipe", "h:tank"]]),
    "E03": ("受け槽の水位", "m",
            [["水", "water", "h:B"]]),
    "E04": ("水位", "m",
            [["長方形", "rect", "h:tank"], ["V字", "v", "h:tank"]]),
    "E05": ("水位", "m",
            [["1段", "n1:low", "h:tank"], ["3段", "n3:low", "h:tank"]]),
    "E06": ("水位", "m",
            [["槽A", "loop", "h:A"], ["槽B", "loop", "h:B"]]),
    "E07": ("水位", "m",
            [["水", "water", "h:t2"], ["エタノール", "ethanol", "h:t2"]]),
    "E08": ("水深", "m",
            [["上流", "rect-laminar:water", "h:flume", 0], ["下流", "rect-laminar:water", "h:flume", -1]]),
    "E09": ("青いマス", "個",
            [["水", "section:water", "fill_cells"]]),
    "E10": ("床の水位", "m",
            [["通常", "flow", "h:floor"], ["増水", "flood", "h:floor"]]),
    "E11": ("水位", "m",
            [["貯留槽", "rig", "h:store"], ["側槽", "rig", "h:side"]]),
    "E12": ("継ぎ目の水深", "m",
            [["継ぎ目", "drape", "h:take/1", 9]]),
    "E13": ("継ぎ目の水深", "m",
            [["たまり", "clog", "h:take/1", 9]]),
    "E14": ("麺の本数", "本",
            [["拾った", "summary", "caught"], ["逃した", "summary", "missed"]]),
    "E15": ("継ぎ目の水深", "m",
            [["10 ℃", "trickle:cold", "h:take/1", 9], ["20 ℃", "trickle:warm", "h:take/1", 9]]),
    "E16": ("床の水位", "m",
            [["割れ目あり", "flow", "h:floor"]]),
    "E17": ("通過時間", "s",
            [["層流", "summary", "travel"]]),
    "E18": ("水深", "m",
            [["上端", "manning:20", "h:plane", 0], ["下端", "manning:20", "h:plane", -1]]),
    "E19": ("筒の水位", "m",
            [["排水時間あり", "timed", "h:tube"]]),
    "E20": ("杯の水位", "m",
            [["注水中", "cycle", "h:cup"]]),
    "E21": ("流量", "m³/s",
            [["出口", "bottle", "q:0"]]),
    "E22": ("水位", "m",
            [["水時計", "clepsydra", "h:clock"]]),
    "E23": ("左右の液面差", "m",
            [["液柱計", "utube:manometer", "diff"]]),
    "E24": ("エタノール量", "mol",
            [["釜", "rayleigh", "parts:pot", "ethanol"], ["受け器", "rayleigh", "parts:receiver", "ethanol"]]),
    "E25": ("アルコール度数", "% vol",
            [["スコットランド", "scotland", "abv"], ["ケンタッキー上段", "kentucky-top", "abv"]]),
    "E26": ("残高", "兆",
            [["銀行A", "money", "h:bank-a"], ["市中", "money", "h:town"]]),
    "E27": ("保有量", "t",
            [["金庫", "gold", "h:vault"], ["市中", "gold", "h:town"]]),
    "E28": ("在庫", "kt",
            [["製錬所A", "rare-metal", "h:refiner-a"], ["市場", "rare-metal", "h:market"]]),
    "E29": ("残量", "モデル単位",
            [["出口1本", "outlets", "h:pool-1"], ["出口2本", "outlets", "h:pool-2"]]),
    "E30": ("血液量", "L",
            [["心臓", "circulation", "h:heart"], ["動脈", "circulation", "h:artery"]]),
    "E31": ("エネルギー", "MJ",
            [["ボイラー", "coal", "h:boiler"], ["送電累計", "coal", "h:grid"]]),
    "E32": ("熱量", "kJ",
            [["凝縮器", "heat-pump", "h:condenser"], ["室内累計", "heat-pump", "h:room"]]),
    "E33": ("くも膜下腔の液量", "mL",
            [["吸収あり", "paired", "h:subarachnoid-1"], ["吸収なし", "paired", "h:subarachnoid-2"]]),
    "E34": ("電子の累計", "パケット",
            [["隔膜なし", "none", "external_electrons"], ["不透過膜", "impermeable", "external_electrons"], ["多孔質膜", "porous", "external_electrons"]]),
    "E35": ("出口に届いた割合", "無次元",
            [["完全混合", "renal-plasma:mixed", "outlet_fraction"], ["遅延管あり", "renal-plasma:delayed", "outlet_fraction"]]),
    "E36": ("負荷へ届いた運動量", "パケット",
            [["空", "empty", "load"], ["油あり", "filled", "load"], ["ロック", "locked", "load"], ["磁気みなし", "magnetic", "load"]]),
    "E37": ("殻の外にある電子", "パケット",
            [["¹H", "protium", "free"], ["²H", "deuterium", "free"], ["³H", "tritium", "free"],
             ["⁷Li* の M殻", "lithium-excited", "M"]]),
    "E38": ("下流へ届いたパケット", "パケット",
            [["capsule", "capsule", "downstream"], ["circle", "circle", "downstream"],
             ["airfoil", "airfoil", "downstream"]]),
    "E39": ("周囲へ排出したパケット", "パケット",
            [["放射流路", "radial", "ambient"]]),
}

AXES = {
    "E14": ("q", "流量", "m³/s"), "E17": ("scale", "粘度倍率", "倍"),
    "E25": ("year", "経過年数", "年"), "E33": ("t", "経過時間", "min"),
    "E34": ("step", "計算ステップ", ""),
    "E36": ("step", "計算ステップ", ""),
    "E37": ("step", "計算ステップ", ""),
    "E38": ("step", "計算ステップ", ""),
    "E39": ("step", "計算ステップ", ""),
    **{k: ("t", "経過日数", "日") for k in ("E26", "E27", "E28")},
}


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
