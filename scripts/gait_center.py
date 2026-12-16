"""Rebuild the gait report from FFSS frames. Run as python -m scripts.gait_center."""
import argparse
import re
from functools import cache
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


def render(data, font_path):
    from PIL import Image, ImageDraw, ImageFont

    @cache
    def font(size):
        return ImageFont.truetype(font_path, size)

    navy, teal, red = "#172c43", "#00877f", "#d44319"
    frames = []
    for poses in zip(*data.values(), strict=True):
        image = Image.new("RGB", (990, 570), "#f4f7fa")
        draw = ImageDraw.Draw(image)

        def label(x, y, text, size=18, color=navy):
            draw.text((x, y), text, font=font(size), fill=color, anchor="mm")

        label(195, 36, "歩行姿勢と重心の位置", 30)
        label(845, 36, f"位相   {poses[0]['phase']:.3f}", 22)
        for k, (name, pose) in enumerate(zip(data, poses, strict=True)):
            ox = 102 + 326 * k

            def point(p):
                return round(ox + p[0] * 106), round(403 - p[1] * 106)

            nodes = pose["nodes"]
            cx, cy = point(pose["center_of_mass"])
            x, y = pose["center_from_stance"]
            draw.rounded_rectangle((ox-90, 75, ox+222, 504), 14, "white")
            label(ox+66, 101, name, 22)
            draw.line((ox-72, 403, ox+199, 403), "#bdcbd4", 2)
            for side, color in [("swing", "#91aabd"), ("stance", navy)]:
                points = [point(nodes[z]) for z in [side+"_foot", side+"_knee", "hip"]]
                draw.line(points, color, 7)
                for u, v in points:
                    draw.ellipse((u-5, v-5, u+5, v+5), color)
            draw.line([point(nodes["hip"]), point(nodes["trunk_tip"])], navy, 9)
            for v in range(cy, 404, 9):
                draw.line((cx, v, cx, v+4), red, 2)
            draw.line((ox, 403, cx, 403), red, 4)
            draw.ellipse((ox-6, 397, ox+6, 409), teal)
            draw.ellipse((cx-10, cy-10, cx+10, cy+10), red, "white", 3)
            label(ox+66, 443, f"水平差   {x:+.3f}", 21, red)
            label(ox+66, 477, f"高さ     {y:.3f}", 20)
        label(110, 535, "●  支持足", 19, teal)
        label(275, 535, "●  重心", 19, red)
        label(653, 535, "5本の棒は同じ線密度 ／ 距離はモデル単位", 18)
        frames.append(image.quantize(128))
    frames[0].save(DOC.with_suffix(".gif"), save_all=True, append_images=frames[1:],
                   duration=90, loop=0)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font", help="Also regenerate the GIF with this Japanese font")
    args = parser.parse_args()
    data = cycles()
    if args.font:
        render(data, args.font)
    DOC.write_text(report(DOC.read_text(encoding="utf-8"), data), encoding="utf-8")
