"""Still projections for the four simulation-based mathematical Christmas trees (no animation).

Source: https://x.com/Math_files/status/2136273723032268974
("20 MATHEMATICAL CHRISTMAS TREES"): MANDELBROT, LORENZ, CONWAY, TURING.
"""

from __future__ import annotations

from fluidlib.math_trees_sim import (
    SOURCE_URL,
    simulate_conway_tree,
    simulate_lorenz_tree,
    simulate_mandelbrot_tree,
    simulate_turing_tree,
)
from fluidlib.timeline import (
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "MANDELBROT": ("z ← z² + c", "|z| > 2 で脱出、脱出時間と滑らかな反復回数"),
    "LORENZ": ("σ = 10, ρ = 28, β = 8/3", "4次ルンゲ・クッタで最大 4,200 点"),
    "CONWAY": ("B3/S23", "左右対称な三角の木マスク上のライフゲーム"),
    "TURING": ("∂u/∂t = D_u ∇²u + f(u, v)", "Gray-Scott 反応拡散と 5 点ラプラシアン"),
}


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="シミュレーションで描く数学のクリスマスツリー", guide=True)


def mandelbrot_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_mandelbrot_tree()
    states = {
        "窓の内側": {"セル": data["inside_count"], "起伏": round(data["max_relief"], 6)},
        "脱出したセル": {"セル": data["escaped_count"], "起伏": round(data["max_relief"], 6)},
    }
    return state_frames_records(states, title="マンデルブロ集合の起伏", unit="", guide=True)


def lorenz_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_lorenz_tree()
    box = data["bounding_box"]
    states = {
        "x の範囲": {"最小": round(box["x_min"], 6), "最大": round(box["x_max"], 6)},
        "y の範囲": {"最小": round(box["y_min"], 6), "最大": round(box["y_max"], 6)},
        "z の範囲": {"最小": round(box["z_min"], 6), "最大": round(box["z_max"], 6)},
    }
    return state_frames_records(states, title="ローレンツ・アトラクタ", unit="", guide=True)


def conway_compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_conway_tree()
    first, last = data["generation_records"][0], data["generation_records"][-1]
    return compare_records(
        title="ライフゲームの世代比較",
        left={"label": "世代 0", "metrics": {"生存セル": first["live"]},
              "verdict": "対称" if first["symmetric"] else "非対称"},
        right={"label": f"世代 {last['generation']}", "metrics": {"生存セル": last["live"]},
               "verdict": "対称" if last["symmetric"] else "非対称"},
        caption="左右対称な種とマスクなら B3/S23 は鏡映対称を保つ。",
    )


def tree_cards() -> list:
    mandel = simulate_mandelbrot_tree()
    lorenz = simulate_lorenz_tree()
    conway = simulate_conway_tree()
    turing = simulate_turing_tree()
    cards = (
        {"id": "mandelbrot", "title": "MANDELBROT", "badge": "z²+c",
         "lines": [f"内側 {mandel['inside_count']}", f"脱出 {mandel['escaped_count']}",
                   {"text": "脱出時間の起伏", "tone": "tip"}]},
        {"id": "lorenz", "title": "LORENZ", "badge": "RK4",
         "lines": [f"{lorenz['points']} 点", f"翼の乗り換え {lorenz['wing_switches']}",
                   {"text": "決定的な軌跡", "tone": "tip"}]},
        {"id": "conway", "title": "CONWAY", "badge": "B3/S23",
         "lines": [f"生存数 {list(conway['live_counts'])}",
                   {"text": "対称を保持" if conway["symmetry_preserved"] else "対称が崩れた", "tone": "tip"}]},
        {"id": "turing", "title": "TURING", "badge": "∇²",
         "lines": [f"分散 {turing['final_variance']:.6f}", f"起伏 {turing['final_relief_height']:.6f}",
                   {"text": "反応拡散の模様", "tone": "tip"}]},
    )
    return card_board_records(
        title="シミュレーション系の 4 本のツリー",
        cards=cards,
        columns=2,
        numbered=True,
        caption=f"出典 {SOURCE_URL}。静止カードのみで、アニメーションは書かない。",
        tags=("マンデルブロ", "ローレンツ", "ライフゲーム", "チューリングパターン"),
    )
