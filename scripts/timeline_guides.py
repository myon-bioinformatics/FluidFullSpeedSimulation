"""Publish FFSS observation tables and optional rich figures from the same runs."""
import argparse
from pathlib import Path

from fluidlib.daniell_cell import simulate_daniell_cell
from fluidlib.link_chain import simulate_link_chain, snake_wave_path
from fluidlib.timeline import (
    bento_records, case_compare_records, state_frames_records, still_frames_records,
    timeline_chart,
)

DOC = Path(__file__).resolve().parents[1] / "docs/timeline-guides.md"


def observations():
    path = snake_wave_path(steps=11, cycles=0.5)
    chain = simulate_link_chain(path + [path[-1]] * 2 + path[-2::-1])["frames"]
    cases = {name: simulate_daniell_cell(kind, steps=20, include_initial=True)["history"]
             for name, kind in (("隔膜なし", "none"), ("不透過膜", "impermeable"), ("多孔質膜", "porous"))}
    return chain, cases


def sections(chain, cases):
    states = {}
    chain_rows = []
    for i, label in [(0, "出発"), (9, "往路"), (10, "到着"), (11, "停止中"),
                     (12, "停止終了"), (13, "復路"), (22, "帰着")]:
        nodes = chain[i]["nodes"]
        values = (*nodes[0], *nodes[-1])
        chain_rows.append(f"| {i} | {label} | " + " | ".join(f"{v:z.3f}" for v in values) + " |")
        states[f"{i} {label}"] = {k: round(v, 3) for k, v in zip(
            ("先頭 x", "先頭 y", "末尾 x", "末尾 y"), values, strict=True)}
    options = dict(y="external_electrons", label="外部回路を通った電子の累計", unit="パケット")
    picks = (0, 1, 2, 10, 20)
    chart = timeline_chart(cases, **options)
    cell_rows = [f"| {i} | " + " | ".join(str(s["y"][i]) for s in chart["series"]) + " |"
                 for i in picks]
    board = bento_records(
        cases, title="最終ステップの電子累計",
        panels=({"id": "electrons", "y": "external_electrons",
                 "label": "外部回路を通った電子の累計", "unit": "パケット", "tone": "accent"},),
        columns=1)
    duel = case_compare_records(
        cases, title="膜なしと多孔質（最終ステップ）",
        left="隔膜なし", right="多孔質膜",
        left_tone="danger", left_verdict="移動なし",
        right_tone="success", right_verdict="移動あり",
        **options)
    return {
        "chain": (chain_rows, state_frames_records(states, title="両端の座標", guide=True)[0]),
        "cell": (cell_rows, still_frames_records(cases, picks=picks, guide=True, **options)[0]),
        "cell-board": (None, board[0]),
        "cell-compare": (None, duel[0]),
    }, chart


def _replace_tag(source, tag, body):
    start, end = f"<!-- {tag} -->", f"<!-- /{tag} -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    return f"{before}{start}\n{body}\n{end}{after}"


def report(source, blocks, *, toon=None):
    for key, (rows, record) in blocks.items():
        if rows is not None:
            tag = f"{key}-rows"
            start = f"<!-- {tag} -->"
            before, rest = source.split(start)
            old, after = rest.split(f"<!-- /{tag} -->")
            body = "\n".join([*old.strip().splitlines()[:2], *rows])
            source = f"{before}{start}\n{body}\n<!-- /{tag} -->{after}"
        if toon is None:
            continue
        tag = key if key in ("cell-board", "cell-compare") else f"{key}-figure"
        source = _replace_tag(source, tag, f"```toon\n{toon.dumps(record)}\n```")
    return source


def rich_markdown(source, chain, blocks, chart, *, toon):
    """Compose the same observations for a display without GIF files or a drawing runtime."""
    outbound, returning = (chain[step]["nodes"] for step in (9, 13))
    chain_view = {
        "title": "往路9・復路13：同じ先頭位置で列の形を比較",
        "x_title": "x（モデル単位）",
        "y_title": "y（モデル単位）",
        "anchors": {"先頭": outbound[0], "往路の末尾": outbound[-1], "復路の末尾": returning[-1]},
        "elements": [
            {"type": "polyline", "name": name, "points": points}
            for name, points in (("9 往路", outbound), ("13 復路", returning))
        ],
    }
    cell_chart = {**chart, "series": [{**series, "mode": "markers"} for series in chart["series"]]}
    views = (("chain", {"spatial": chain_view}), ("cell", {"multi-series": cell_chart}))
    for key, record in views:
        source = _replace_tag(source, f"{key}-preview", f"```toon\n{toon.dumps(record)}\n```")
    return report(source, blocks, toon=toon)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--publish", action="store_true", help="Include DRAgoWing GIFs and TOON")
    mode.add_argument("--rich-markdown", action="store_true", help="Write an asset-free Markdown+TOON exhibit to stdout")
    args = parser.parse_args()
    chain, cases = observations()
    blocks, chart = sections(chain, cases)
    source = DOC.read_text(encoding="utf-8")
    if args.rich_markdown:
        import toon_format as toon

        print(rich_markdown(source, chain, blocks, chart, toon=toon), end="")
        raise SystemExit(0)
    toon = None
    if args.publish:
        import toon_format as toon
        from draglib.gif import chain_gif_bytes, series_gif_bytes

        DOC.with_name("chain-return.gif").write_bytes(chain_gif_bytes(chain, delay_cs=18))
        DOC.with_name("cell-transfer.gif").write_bytes(series_gif_bytes(
            chart["series"], frames=len(chart["series"][0]["x"]) - 1, delay_cs=18))
    updated = report(source, blocks, toon=toon)
    if args.publish:
        DOC.write_text(updated, encoding="utf-8")
    elif updated != source:
        parser.error("published tables differ from observations, regenerate with --publish")
