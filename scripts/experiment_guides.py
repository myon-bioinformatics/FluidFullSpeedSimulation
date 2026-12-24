"""Compose rich Markdown from FFSS observation records."""
import argparse

from fluidlib.experiment_observations import MEASUREMENTS, observations, series_inputs
from fluidlib.timeline import guide_views


# Editorial titles and reading cues only.
EXHIBITS = {
    "E01": ("水槽は何を足し合わせるか",
            "一定の速さで注ぐと、同じ時間に増える高さも等しい。最初の記録は注ぎ始めてから0.5秒後である。"),
    "E02": ("細管からの排水",
            "水面が下がるにつれて管を押す圧力差が小さくなる。前半と後半で同じ時間に下がる高さを比べよう。"),
    "E03": ("管の向こうに水が届くまで",
            "1.20秒の記録はゼロで、1.22秒には水が届いている。到着の瞬間をこの2点からさらに細かく特定することはできない。"),
    "E04": ("堰の形と落ち着く水位",
            "流入が同じでも、堰の形で水位と流出量の関係が変わる。終盤には長方形の方が高い。"),
    "E05": ("浮き弁が応答するまで",
            "弁の利得を低くそろえる。応答の異なる二つの条件で、途中のずれと終盤の一致を見比べよう。"),
    "E06": ("二つの槽を巡る水",
            "初めは槽Aが高く、最後は槽Bが高い。管を通っている水もあるため、槽の水位だけで全体の量を判断できない。"),
    "E07": ("流体を替えたときの第2槽",
            "最初の記録では水の方が高い。後半では順序が逆になる。立ち上がりと最終水位は別々に比べよう。"),
    "E08": ("樋を進む水の先端",
            "長方形の樋の両端を見る。上流に水がある間も下流が乾いている区間が、伝わる遅れを示す。"),
    "E09": ("水の断面を数える",
            "各断面で青いマスだけを数えた。水深を段数に丸めた表示なので、同じ個数でも実際の水量が等しいとは限らない。"),
    "E10": ("流しそうめんの樋からあふれる水",
            "通常流と増水時で床に届く水を比べる。床の値がゼロの間も樋の中では水が流れている。"),
    "E11": ("分流した水はどこにたまるか",
            "貯留槽と側槽は異なるタイミングで満たされる。水位の差をそのまま流量の差とは読めない。"),
    "E12": ("長い麺が引っかかる継ぎ目",
            "150秒から1秒だけ水を足す。継ぎ目に生じる短い変化を追おう。水深が戻っても、麺の尾まで通過したとは限らない。"),
    "E13": ("たまった麺が流れ出すとき",
            "182秒から183秒にかけて水深が急に下がる。束が流れ出すとせき止めていた水も抜ける。次に同じ変化が現れるのは267秒から268秒である。"),
    "E14": ("箸で拾える本数",
            "横軸は流量の異なる独立した試行である。流れが速いほど箸の届く区間にとどまる時間が短い。各試行の合計は30本になる。"),
    "E15": ("冷水と常温での立ち上がり",
            "冷たい水は途中の水深が小さい。最後の値がほぼ重なるので、変化の途中も確認しよう。"),
    "E16": ("竹の割れ目から漏れる水",
            "小さな漏れも時間とともに床にたまる。縦軸は床にたまった水の高さで、毎秒の漏れ量とは異なる。"),
    "E17": ("粘度を上げると到着はどう変わるか",
            "水の粘度を基準の1倍とした。層流の樋で倍率を上げると通過時間が延びる。各点は別の粘度での試行である。"),
    "E18": ("雨が斜面を下るとき",
            "斜面を20区間に分けた。下端には上流からも水が届く。降雨が終わったあとの両端の引き方を比べよう。"),
    "E19": ("鹿威しが傾く前後",
            "ゆっくりたまり、短時間で空になる。49.35秒からの数点を追うと、排水にも時間がかかることが分かる。"),
    "E20": ("サイフォンが働き始める杯",
            "注水は続いている。水位が上昇から下降へ移るのは、サイフォンの流出が流入を上回るためである。"),
    "E21": ("マリオットびんの一定流量",
            "水面が空気管の下端を通過するまでは流量がほぼ一定に保たれる。その後は水面の低下とともに流量が小さくなる。"),
    "E22": ("水時計の目盛り",
            "上ほど広い器を使う。水位が一定の速さで下がれば、高さを等分した目盛りで時間を読める。空になった後の点は区別しよう。"),
    "E23": ("U字管の模型で見えない揺れ",
            "この計算では差がゼロに近づき、符号が反転しない。流体の慣性を省いた模型の限界であり、実物が振動しないという結論は出せない。"),
    "E24": ("蒸留で移るエタノール",
            "釜で減った分が受け器に移る。二つの値を足すと、容器が変わっても全体の物質量を追える。"),
    "E25": ("樽の中で度数が変わる向き",
            "初めの度数は同じでも、二つの環境で変化の向きが分かれる。度数が上がっても、樽の中の液体が増えたことにはならない。"),
    "E26": ("資金が市中に届くまで",
            "銀行Aと市中全体を比較する。中央銀行からの供給が続く間にも、入る速さと出る速さがつり合うと残高の変化は小さくなる。"),
    "E27": ("金庫を出た金の行き先",
            "初めに金庫にある128トンが各拠点に分かれる。金庫と市中のほかに、銀行や証券会社、輸送中の分もある。"),
    "E28": ("レアメタルの輸送と加工",
            "輸送に30日かかる。製錬所の在庫が減り始めても市場には製品が届き続ける。市場から鉱山に戻る経路はない。"),
    "E29": ("出口の数と計算誤差",
            "合計の排出能力をそろえて弁ごとに独立に計算した。図では重なって見える小さなずれを表で確認しよう。槽ごとにまとめて解く既定方式ではこのずれを避けられる。"),
    "E30": ("循環を始めた直後の配分",
            "全量を心臓に置いた仮の初期状態から、動脈などに分かれていく。量が安定した後も流れは続く。拍動の波形は扱わない。"),
    "E31": ("発電所で熱が電気に変わるまで",
            "石炭火力の模型で、ボイラーに今ある熱と送電先に届いた累計を比べる。両者を割っても発電効率にはならない。"),
    "E32": ("暖房の立ち上がり",
            "凝縮器に熱がたまり、室内へ届いた熱の累計が増えていく。累計の傾きが暖房出力に対応する。室温はこの図からは読めない。"),
    "E33": ("吸収を止めた模型の一日",
            "同じ回路で吸収あり・なしを並べ、定常状態から始めた。産生を毎分0.35 mLに固定した。吸収を止めた側は1440分後に504 mL多くなる。圧力の変化を含まない模型である。"),
    "E34": ("外部回路の最初の一歩",
            "不透過膜では最初の2パケットで止まる。多孔質膜ではイオンが移動できるので、次のステップでも増える。横軸に実時間の設定はない。"),
    "E35": ("平均が同じでも到着は違う",
            "平均通過時間を4.8秒にそろえた腎血漿の模型である。片方は平均の半分を管の遅れに割り当てた。最初の到着と、半分が出るまでの時間を別々に比べよう。"),
    "E36": ("油室があると遅れ、空だと届かない",
            "同じ駆動パケットを空・油あり・ロック・磁気みなしで渡す。油ありだけ油室にたまり、ロックがいちばん早く負荷へ届く。3Dの継手形状は扱わない。"),
    "E37": ("殻を槽とみなすと電子は内側へ落ちる",
            "水素同位体は N だけ違い、自由電子の落ち方は同じ。リチウム励起は M 殻が遅れのバッファになる。模型史と同位体在庫は静止コマ側。"),
    "E38": ("バイパスを回っても総量は減らない",
            "capsule・circle・airfoil で同じトポロジの整数パケットを上流から下流へ渡す。円柱の Cp とダランベールは SSIS 参照の受入。流線アニメは足さない。"),
    "E39": ("隙間を流しても総量は減らない",
            "供給 → 隙間 → 周囲の整数パケット。吸着力と放射流速は SSIS の非粘性参照の受入。機械チャックのカタログや再生ループは足さない。"),
}

# Indices refer to default runs only. Adjacent samples bracket the transitions.
FOCUS = {
    "E03": (0, 59, 60, 61, 249), "E12": (0, 148, 149, 150, 151, 152, 174),
    "E13": (0, 181, 182, 183, 266, 267, 309), "E19": (0, 46, 47, 48, 49, 205),
    "E20": (0, 41, 42, 43, 44, 57, 200), "E28": (0, 28, 29, 30, 60, 239),
    "E34": (0, 1, 9, 19), "E35": (0, 9, 10, 11, 14, 17, 40, 240),
    "E36": (0, 1, 4, 9, 19), "E37": (0, 1, 2, 4, 19),
    "E38": (0, 1, 4, 8, 12, 24),
    "E39": (0, 1, 4, 8, 12, 24),
}


def exhibit(key, runs, *, toon):
    title, cue = EXHIBITS[key]
    cases, options = series_inputs(key, runs)
    view = guide_views(cases, picks=FOCUS.get(key), **options)
    chart = view["chart"]
    x, y = chart["axes"]["x"], chart["axes"]["y"]
    heading = f'{x["label"]}（{x["unit"]}）' if x["unit"] else x["label"]
    rows = ["| " + " | ".join([heading, *cases]) + " |", "|" + "---:|" * (len(cases) + 1)]
    for values in view["rows"]:
        rows.append("| " + " | ".join(f"{v:.6g}" for v in values) + " |")

    def fence(record):
        return "```toon\n" + toon.dumps(record) + "\n```"

    parts = [
        f"## {key}　{title}", cue,
        f'**{y["label"]}（{y["unit"]}）**　各系列の記録{view["total"]}点のうち{len(chart["series"][0]["x"])}点を表示。',
        fence({"multi-series": chart}),
        "\n".join(rows), fence(view["frames"]),
    ]
    if key == "E37":
        from fluidlib.atom_fluid import atomic_model_lesson_records, isotope_inventory_records

        parts.extend([
            "同位体在庫は Z/N/A/e の整数だけを並置する（中割りしない）。",
            fence(isotope_inventory_records()[0]),
            "原子模型の変遷は文言コマの手送り（軌道アニメは足さない）。",
            fence(atomic_model_lesson_records()[0]),
        ])
    if key == "E38":
        from fluidlib.bernoulli_bodies_guide import (
            bernoulli_stages_board,
            body_compare_records,
            numeric_frames,
        )

        parts.extend([
            "Bernoulli の段階は番号付きカード（流線の中割りはしない）。",
            fence(bernoulli_stages_board()[0]),
            "円柱と翼型のバイパス保存を対比する。",
            fence(body_compare_records()[0]),
            "円柱ポテンシャルの Cp 受入コマ。",
            fence(numeric_frames()[0]),
        ])
    if key == "E39":
        from fluidlib.bernoulli_gripper_guide import (
            gripper_stages_board,
            lift_compare_records,
            numeric_frames as gripper_numeric_frames,
        )

        parts.extend([
            "Bernoulli グリッパの段階は番号付きカード（機械チャックは書かない）。",
            fence(gripper_stages_board()[0]),
            "隙間高さを半分にしたときの吸着力を対比する。",
            fence(lift_compare_records()[0]),
            "放射流・負圧・吸着力の受入コマ。",
            fence(gripper_numeric_frames()[0]),
        ])
    return "\n\n".join(parts)


def _check_keys(keys):
    if not keys or len(set(keys)) != len(keys) or set(keys) - EXHIBITS.keys():
        raise ValueError("select distinct experiment IDs")


def experiment_graph(keys):
    """Project experiment → quantity → case labels for DRAW without running simulations."""
    _check_keys(keys)
    labels = {"root": "FFSS"}
    edges = []
    for key in keys:
        quantity, unit, sources = MEASUREMENTS[key]
        labels[key] = f"{key} {quantity}" + (f"（{unit}）" if unit else "")
        edges.append(["root", key])
        for i, (name, *_) in enumerate(sources):
            child = f"{key}_{i}"
            labels[child] = name
            edges.append([key, child])
    return {"title": "実験と観測条件", "nodes": list(labels), "edges": edges, "node_labels": labels}


def guide(keys, *, toon, read=observations):
    _check_keys(keys)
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
    parser.add_argument("keys", nargs="*", metavar="E01…E39")
    parser.add_argument("--all", action="store_true")
    args = parser.parse_args()
    if args.all and args.keys:
        parser.error("choose either --all or experiment IDs")
    if args.all:
        args.keys = list(EXHIBITS)
    if not args.keys or set(args.keys) - EXHIBITS.keys():
        parser.error("choose --all or IDs from E01 to E39")
    import toon_format

    print(guide(args.keys, toon=toon_format), end="")
