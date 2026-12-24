"""Compose rich Markdown from FFSS observation records."""
import argparse

from fluidlib.experiment_observations import MEASUREMENTS, experiment_tables, observations, series_inputs
from fluidlib.timeline import guide_views


# Editorial titles and reading cues only.
EXHIBITS = {row["key"]: (row["title"], row["cue"]) for row in experiment_tables()["exhibits"]}   # 📜 fluidlib/experiments.toon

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
