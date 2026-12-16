"""Rich Markdown from default FFSS experiments. No simulation or rendering here."""
import argparse

from fluidlib.simulation_inputs import sample_indices
from fluidlib.timeline import still_frames_records, timeline_chart


# Title, vertical quantity, unit, reading cue, (legend, run, source field) pairs.
# An integer following a field selects a recorded spatial cell.
EXHIBITS = {
    "E01": ("水槽は何を足し合わせるか", "水位", "m",
            "一定の速さで注ぐと、同じ時間に増える高さも等しい。最初の記録は注ぎ始めてから0.5秒後である。",
            [("注水", "fill", "h:tank")]),
    "E02": ("細管からの排水", "水位", "m",
            "水面が下がるにつれて管を押す圧力差が小さくなる。前半と後半で同じ時間に下がる高さを比べよう。",
            [("水", "water:pipe", "h:tank")]),
    "E03": ("管の向こうに水が届くまで", "受け槽の水位", "m",
            "1.20秒の記録はゼロで、1.22秒には水が届いている。到着の瞬間をこの2点からさらに細かく特定することはできない。",
            [("水", "water", "h:B")]),
    "E04": ("堰の形と落ち着く水位", "水位", "m",
            "流入が同じでも、堰の形で水位と流出量の関係が変わる。終盤には長方形の方が高い。",
            [("長方形", "rect", "h:tank"), ("V字", "v", "h:tank")]),
    "E05": ("浮き弁が応答するまで", "水位", "m",
            "弁の利得を低くそろえる。応答の異なる二つの条件で、途中のずれと終盤の一致を見比べよう。",
            [("1段", "n1:low", "h:tank"), ("3段", "n3:low", "h:tank")]),
    "E06": ("二つの槽を巡る水", "水位", "m",
            "初めは槽Aが高く、最後は槽Bが高い。管を通っている水もあるため、槽の水位だけで全体の量を判断できない。",
            [("槽A", "loop", "h:A"), ("槽B", "loop", "h:B")]),
    "E07": ("流体を替えたときの第2槽", "水位", "m",
            "最初の記録では水の方が高い。後半では順序が逆になる。立ち上がりと最終水位は別々に比べよう。",
            [("水", "water", "h:t2"), ("エタノール", "ethanol", "h:t2")]),
    "E08": ("樋を進む水の先端", "水深", "m",
            "長方形の樋の両端を見る。上流に水がある間も下流が乾いている区間が、伝わる遅れを示す。",
            [("上流", "rect-laminar:water", "h:flume", 0),
             ("下流", "rect-laminar:water", "h:flume", -1)]),
    "E09": ("水の断面を数える", "青いマス", "個",
            "各断面で青いマスだけを数えた。水深を段数に丸めた表示なので、同じ個数でも実際の水量が等しいとは限らない。",
            [("水", "section:water", "lines")]),
    "E10": ("流しそうめんの樋からあふれる水", "床の水位", "m",
            "通常流と増水時で床に届く水を比べる。床の値がゼロの間も樋の中では水が流れている。",
            [("通常", "flow", "h:floor"), ("増水", "flood", "h:floor")]),
    "E11": ("分流した水はどこにたまるか", "水位", "m",
            "貯留槽と側槽は異なるタイミングで満たされる。水位の差をそのまま流量の差とは読めない。",
            [("貯留槽", "rig", "h:store"), ("側槽", "rig", "h:side")]),
    "E12": ("長い麺が引っかかる継ぎ目", "継ぎ目の水深", "m",
            "150秒から1秒だけ水を足す。継ぎ目に生じる短い変化を追おう。水深が戻っても、麺の尾まで通過したとは限らない。",
            [("継ぎ目", "drape", "h:take/1", 9)]),
    "E13": ("たまった麺が流れ出すとき", "継ぎ目の水深", "m",
            "182秒から183秒にかけて水深が急に下がる。束が流れ出すとせき止めていた水も抜ける。次に同じ変化が現れるのは267秒から268秒である。",
            [("たまり", "clog", "h:take/1", 9)]),
    "E14": ("箸で拾える本数", "麺の本数", "本",
            "横軸は流量の異なる独立した試行である。流れが速いほど箸の届く区間にとどまる時間が短い。各試行の合計は30本になる。",
            [("拾った", "summary", "caught"), ("逃した", "summary", "missed")]),
    "E15": ("冷水と常温での立ち上がり", "継ぎ目の水深", "m",
            "冷たい水は途中の水深が小さい。最後の値がほぼ重なるので、変化の途中も確認しよう。",
            [("10 ℃", "trickle:cold", "h:take/1", 9), ("20 ℃", "trickle:warm", "h:take/1", 9)]),
    "E16": ("竹の割れ目から漏れる水", "床の水位", "m",
            "小さな漏れも時間とともに床にたまる。縦軸は床にたまった水の高さで、毎秒の漏れ量とは異なる。",
            [("割れ目あり", "flow", "h:floor")]),
    "E17": ("粘度を上げると到着はどう変わるか", "通過時間", "s",
            "水の粘度を基準の1倍とした。層流の樋で倍率を上げると通過時間が延びる。各点は別の粘度での試行である。",
            [("層流", "summary", "travel")]),
    "E18": ("雨が斜面を下るとき", "水深", "m",
            "斜面を20区間に分けた。下端には上流からも水が届く。降雨が終わったあとの両端の引き方を比べよう。",
            [("上端", "manning:20", "h:plane", 0), ("下端", "manning:20", "h:plane", -1)]),
    "E19": ("鹿威しが傾く前後", "筒の水位", "m",
            "ゆっくりたまり、短時間で空になる。49.35秒からの数点を追うと、排水にも時間がかかることが分かる。",
            [("排水時間あり", "timed", "h:tube")]),
    "E20": ("サイフォンが働き始める杯", "杯の水位", "m",
            "注水は続いている。水位が上昇から下降へ移るのは、サイフォンの流出が流入を上回るためである。",
            [("注水中", "cycle", "h:cup")]),
    "E21": ("マリオットびんの一定流量", "流量", "m³/s",
            "水面が空気管の下端を通過するまでは流量がほぼ一定に保たれる。その後は水面の低下とともに流量が小さくなる。",
            [("出口", "bottle", "q:0")]),
    "E22": ("水時計の目盛り", "水位", "m",
            "上ほど広い器を使う。水位が一定の速さで下がれば、高さを等分した目盛りで時間を読める。空になった後の点は区別しよう。",
            [("水時計", "clepsydra", "h:clock")]),
    "E23": ("U字管の模型で見えない揺れ", "左右の液面差", "m",
            "この計算では差がゼロに近づき、符号が反転しない。流体の慣性を省いた模型の限界であり、実物が振動しないという結論は出せない。",
            [("液柱計", "utube:manometer", "diff")]),
    "E24": ("蒸留で移るエタノール", "エタノール量", "mol",
            "釜で減った分が受け器に移る。二つの値を足すと、容器が変わっても全体の物質量を追える。",
            [("釜", "rayleigh", "parts:pot", "ethanol"), ("受け器", "rayleigh", "parts:receiver", "ethanol")]),
    "E25": ("樽の中で度数が変わる向き", "アルコール度数", "% vol",
            "初めの度数は同じでも、二つの環境で変化の向きが分かれる。度数が上がっても、樽の中の液体が増えたことにはならない。",
            [("スコットランド", "scotland", "abv"), ("ケンタッキー上段", "kentucky-top", "abv")]),
    "E26": ("資金が市中に届くまで", "残高", "兆",
            "銀行Aと市中全体を比較する。中央銀行からの供給が続く間にも、入る速さと出る速さがつり合うと残高の変化は小さくなる。",
            [("銀行A", "money", "h:bank-a"), ("市中", "money", "h:town")]),
    "E27": ("金庫を出た金の行き先", "保有量", "t",
            "初めに金庫にある128トンが各拠点に分かれる。金庫と市中のほかに、銀行や証券会社、輸送中の分もある。",
            [("金庫", "gold", "h:vault"), ("市中", "gold", "h:town")]),
    "E28": ("レアメタルの輸送と加工", "在庫", "kt",
            "輸送に30日かかる。製錬所の在庫が減り始めても市場には製品が届き続ける。市場から鉱山に戻る経路はない。",
            [("製錬所A", "rare-metal", "h:refiner-a"), ("市場", "rare-metal", "h:market")]),
    "E29": ("出口の数と計算誤差", "残量", "モデル単位",
            "合計の排出能力をそろえて弁ごとに独立に計算した。図では重なって見える小さなずれを表で確認しよう。槽ごとにまとめて解く既定方式ではこのずれを避けられる。",
            [("出口1本", "outlets", "h:pool-1"), ("出口2本", "outlets", "h:pool-2")]),
    "E30": ("循環を始めた直後の配分", "血液量", "L",
            "全量を心臓に置いた仮の初期状態から、動脈などに分かれていく。量が安定した後も流れは続く。拍動の波形は扱わない。",
            [("心臓", "circulation", "h:heart"), ("動脈", "circulation", "h:artery")]),
    "E31": ("発電所で熱が電気に変わるまで", "エネルギー", "MJ",
            "石炭火力の模型で、ボイラーに今ある熱と送電先に届いた累計を比べる。両者を割っても発電効率にはならない。",
            [("ボイラー", "coal", "h:boiler"), ("送電累計", "coal", "h:grid")]),
    "E32": ("暖房の立ち上がり", "熱量", "kJ",
            "凝縮器に熱がたまり、室内へ届いた熱の累計が増えていく。累計の傾きが暖房出力に対応する。室温はこの図からは読めない。",
            [("凝縮器", "heat-pump", "h:condenser"), ("室内累計", "heat-pump", "h:room")]),
    "E33": ("吸収を止めた模型の一日", "くも膜下腔の液量", "mL",
            "同じ回路で吸収あり・なしを並べ、定常状態から始めた。産生を毎分0.35 mLに固定した。吸収を止めた側は1440分後に504 mL多くなる。圧力の変化を含まない模型である。",
            [("吸収あり", "paired", "h:subarachnoid-1"), ("吸収なし", "paired", "h:subarachnoid-2")]),
    "E34": ("外部回路の最初の一歩", "電子の累計", "パケット",
            "不透過膜では最初の2パケットで止まる。多孔質膜ではイオンが移動できるので、次のステップでも増える。横軸に実時間の設定はない。",
            [("隔膜なし", "none", "external_electrons"), ("不透過膜", "impermeable", "external_electrons"),
             ("多孔質膜", "porous", "external_electrons")]),
    "E35": ("平均が同じでも到着は違う", "出口に届いた割合", "無次元",
            "平均通過時間を4.8秒にそろえた腎血漿の模型である。片方は平均の半分を管の遅れに割り当てた。最初の到着と、半分が出るまでの時間を別々に比べよう。",
            [("完全混合", "renal-plasma:mixed", "outlet_fraction"), ("遅延管あり", "renal-plasma:delayed", "outlet_fraction")]),
}

AXES = {
    "E14": ("q", "流量", "m³/s"), "E17": ("scale", "粘度倍率", "倍"),
    "E25": ("year", "経過年数", "年"), "E33": ("t", "経過時間", "min"),
    "E34": ("step", "計算ステップ", ""),
    **{k: ("t", "経過日数", "日") for k in ("E26", "E27", "E28")},
}
# Indices refer to default runs only. Adjacent samples bracket the transitions.
FOCUS = {
    "E03": (0, 59, 60, 61, 249), "E12": (0, 148, 149, 150, 151, 152, 174),
    "E13": (0, 181, 182, 183, 266, 267, 309), "E19": (0, 46, 47, 48, 49, 205),
    "E20": (0, 41, 42, 43, 44, 57, 200), "E28": (0, 28, 29, 30, 60, 239),
    "E34": (0, 1, 9, 19), "E35": (0, 9, 10, 11, 14, 17, 40, 240),
}


def observations(key):
    import fluidfullspeedsimulation as ff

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


def exhibit(key, runs, *, toon):
    title, label, unit, cue, sources = EXHIBITS[key]
    x, axis, x_unit = AXES.get(key, ("t", "経過時間", "s"))
    cases = {}
    for name, run, field, *component in sources:
        rows = []
        for row in runs[run]:
            value = row[field]
            if field == "lines":
                value = sum(line.count("🟦") for line in value)
            elif component:
                value = value[component[0]]
            rows.append({x: row[x], "value": value})
        cases[name] = rows

    options = dict(x=x, x_label=axis, x_unit=x_unit, y="value", label=label, unit=unit)
    chart = timeline_chart(cases, **options)
    series = chart["series"]
    n = len(series[0]["x"])
    picks = FOCUS.get(key, sorted(sample_indices(n - 1, 6)))
    frames = still_frames_records(cases, picks=picks, guide=True, body="checklist", **options)[0]
    indices = sorted(sample_indices(n - 1, 81).union(picks))
    points = [{**s, "mode": "markers", **{a: [s[a][i] for i in indices] for a in ("x", "y")}}
              for s in series]
    heading = f"{axis}（{x_unit}）" if x_unit else axis
    rows = ["| " + " | ".join([heading, *cases]) + " |", "|" + "---:|" * (len(cases) + 1)]
    for i in picks:
        values = [series[0]["x"][i], *(s["y"][i] for s in series)]
        rows.append("| " + " | ".join(f"{v:.6g}" for v in values) + " |")

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    return "\n\n".join([
        f"## {key}　{title}", cue,
        f"**{label}（{unit}）**　各系列の記録{n}点のうち{len(indices)}点を表示。",
        fence({"multi-series": {**chart, "series": points}}),
        "\n".join(rows), fence(frames),
    ])


def guide(keys, *, toon, read=observations):
    if not keys or len(set(keys)) != len(keys):
        raise ValueError("select distinct experiment IDs")
    sections = [exhibit(k, read(k), toon=toon) for k in keys]
    selection = ["--all"] if list(keys) == list(EXHIBITS) else keys
    command = (
        "site=../myon-bioinformatics.github.io\n"
        "export PYTHONPATH=$site/vendor\n"
        "python -m scripts.experiment_guides \\\n"
        + " \\\n".join("  " + " ".join(selection[i:i + 6]) for i in range(0, len(selection), 6))
        + " > guide.md"
    )
    return "\n\n---\n\n".join([
        "# 変化を読む実験室　" + (keys[0] if len(keys) == 1 else f"{len(keys)}の実験") + "\n\n"
        "図の点は計算で記録した値である。点の間は補間していない。表は代表点を有効数字6桁で示す。"
        "コマ送りでは同じ観測を元の精度で比較できる。",
        *sections,
        "## 再現手順\n\n[FFSS](https://github.com/myon-bioinformatics/FluidFullSpeedSimulation) と"
        "[Portfolio](https://github.com/myon-bioinformatics/myon-bioinformatics.github.io) を同じ親フォルダに置く。"
        "FFSS直下で次を実行する。\n\n"
        f"```sh\n{command}\n```",
    ]) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keys", nargs="*", metavar="E01…E35")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    if args.all and args.keys:
        parser.error("choose either --all or experiment IDs")
    if args.all:
        args.keys = list(EXHIBITS)
    if not args.keys or set(args.keys) - EXHIBITS.keys():
        parser.error("choose --all or IDs from E01 to E35")
    import toon_format

    print(guide(args.keys, toon=toon_format), end="")
