"""Publish FFSS observation tables and optional rich figures from the same runs."""
import argparse
from pathlib import Path

from fluidlib.daniell_cell import simulate_daniell_cell
from fluidlib.link_chain import simulate_link_chain, snake_wave_path
from fluidlib.timeline import state_frames_records, still_frames_records, timeline_chart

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
    return {
        "chain": (chain_rows, state_frames_records(states, title="両端の座標", guide=True)[0]),
        "cell": (cell_rows, still_frames_records(cases, picks=picks, guide=True, **options)[0]),
    }, chart


def report(source, blocks, *, toon=None):
    for key, (rows, record) in blocks.items():
        for suffix, body in [("rows", "\n".join(rows)),
                             ("figure", None if toon is None else f"```toon\n{toon.dumps(record)}\n```")]:
            if body is None:
                continue
            tag = f"{key}-{suffix}"
            start, end = f"<!-- {tag} -->", f"<!-- /{tag} -->"
            before, rest = source.split(start)
            old, after = rest.split(end)
            if suffix == "rows":
                body = "\n".join([*old.strip().splitlines()[:2], body])
            source = f"{before}{start}\n{body}\n{end}{after}"
    return source


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true", help="Include DRAgoWing GIFs and TOON")
    args = parser.parse_args()
    chain, cases = observations()
    blocks, chart = sections(chain, cases)
    toon = None
    if args.publish:
        import toon_format as toon
        from draglib.gif import chain_gif_bytes, series_gif_bytes

        DOC.with_name("chain-return.gif").write_bytes(chain_gif_bytes(chain, delay_cs=18))
        DOC.with_name("cell-transfer.gif").write_bytes(series_gif_bytes(
            chart["series"], frames=len(chart["series"][0]["x"]) - 1, delay_cs=18))
    source = DOC.read_text(encoding="utf-8")
    updated = report(source, blocks, toon=toon)
    if args.publish:
        DOC.write_text(updated, encoding="utf-8")
    elif updated != source:
        parser.error("published tables differ from observations, regenerate with --publish")
