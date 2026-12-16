"""Rebuild the gait report from FFSS frames. Run as python -m scripts.gait_center."""
import argparse
import re
from pathlib import Path

from fluidlib.foot_gait import simulate_foot_gait_cycle

DOC = Path(__file__).resolve().parents[1] / "docs/gait-center.md"
STYLES = {"walk": "歩行", "march": "行進", "sprint": "全力走"}


def cycles():
    return {title: simulate_foot_gait_cycle(style, steps=41)["frames"]
            for style, title in STYLES.items()}


def report(source, data):
    """Refresh marked tables while keeping the surrounding Markdown editable."""
    def row(title, frame):
        x, y = frame["center_from_stance"]
        return f"| {title} | {x:+.3f} | {y:.3f} |"

    march = data["行進"]
    sections = {
        "middle": [row(title, frames[20]) for title, frames in data.items()],
        "start": [row(f"{frame['phase']:.3f}", frame) for frame in march[:3]],
    }
    for key, rows in sections.items():
        start, end = f"<!-- {key} -->", f"<!-- /{key} -->"
        before, block = source.split(start)
        table, after = block.split(end)
        header, separator = table.strip().splitlines()[:2]
        source = before + "\n".join([start, header, separator, *rows, end]) + after
    drop = march[0]["center_from_stance"][1] - march[1]["center_from_stance"][1]
    return re.sub(r"約[0-9.]+下がる", f"約{drop:.3f}下がる", source)


def charts(data):
    """Keep phase order, including the distinct endpoints of the march."""
    for index, label in enumerate(("水平差", "重心の高さ")):
        yield {
            "title": f"支持足からの{label}",
            "axes": {
                "x": {"label": "位相", "unit": "無次元", "type": "continuous"},
                "y": {"label": label, "unit": "モデル単位", "type": "continuous"},
            },
            "series": [
                {"name": name, "mode": "markers",
                 "x": [frame["phase"] for frame in frames],
                 "y": [frame["center_from_stance"][index] for frame in frames]}
                for name, frames in data.items()
            ],
        }


def rich_markdown(source, data, *, toon):
    """Replace the GIF and its legend with portable plots of the same samples."""
    text = report(source, data).split("## 再現手順", 1)[0]
    intro, rest = text.split("![", 1)
    _, tables = rest.split("## 位相 0.500 の比較", 1)
    plots = ["```toon\n" + toon.dumps({"multi-series": chart}) + "\n```"
             for chart in charts(data)]
    return (intro + "横軸は半周期の位相。各姿勢の41点を補間せずに示す。"
            "水平差は正が前方、負が後方である。\n\n"
            + "\n\n".join(plots) + "\n\n## 位相 0.500 の比較" + tables.rstrip() + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rich-markdown", action="store_true", help="Export Markdown + TOON to stdout")
    mode.add_argument("--font", help="Also regenerate the GIF with this Japanese font")
    args = parser.parse_args()
    data = cycles()
    if args.rich_markdown:
        import toon_format as toon

        print(rich_markdown(DOC.read_text(encoding="utf-8"), data, toon=toon), end="")
        raise SystemExit(0)
    if args.font:
        from PIL import Image, ImageDraw, ImageFont
        from draglib.gait import gait_comparison_gif

        DOC.with_suffix(".gif").write_bytes(gait_comparison_gif(
            data, args.font, image_modules=(Image, ImageDraw, ImageFont)))
    DOC.write_text(report(DOC.read_text(encoding="utf-8"), data), encoding="utf-8")
