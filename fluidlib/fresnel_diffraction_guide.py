"""Still projections for Fresnel diffraction intensity (no spiral animation).

Maps the intensity curve onto existing rich-Markdown records.
Theme follows Pages ``theme: auto``.
"""

from __future__ import annotations

from .fresnel_diffraction_sim import simulate_fresnel_diffraction
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 螺旋": (
        "C(t)+iS(t) = ∫_0^t exp(i π u² / 2) du",
        "極限は (1+i)/2。螺旋そのものは動かさない。",
    ),
    "02 強度": (
        "画面の約束は I = 1/2 |chord|²",
        "弦は反対側の眼 (−1/2, −1/2) へ結ぶ。",
    ),
    "03 影の縁": (
        "幾何学的な影の縁 t=0 では I=1/4",
        "離散標本を SSIS 閉形式と比べる。",
    ),
    "04 第一峰": (
        "照明側の最初の峰はおよそ 1.370",
        "動画の印刷 1.37 は表示ラベルであり、模型をその桁に合わせていない。",
    ),
}


def fresnel_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="フレネル回折の離散強度（静止）", guide=guide, tabs=tabs)


def fresnel_stages_board() -> list:
    cards = (
        {
            "id": "spiral",
            "title": "螺旋",
            "badge": "C+iS",
            "lines": ["Fresnel 積分", "極限 (1+i)/2", {"text": "静止", "tone": "tip"}],
        },
        {
            "id": "intensity",
            "title": "強度",
            "badge": "I",
            "lines": ["1/2 |chord|²", "反対側の眼", {"text": "閉形式は SSIS", "tone": "tip"}],
        },
        {
            "id": "edge",
            "title": "影の縁",
            "badge": "1/4",
            "lines": ["t=0", "I=1/4", {"text": "離散標本", "tone": "tip"}],
        },
        {
            "id": "peak",
            "title": "第一峰",
            "badge": "1.37",
            "lines": ["動画ラベル", "模型は 1.370 付近", {"text": "合わせ込みなし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="フレネル回折の四枚",
        cards=cards,
        columns=2,
        numbered=True,
        legend=(
            {"key": "closed", "label": "閉形式", "tone": "info", "mark": "∫"},
            {"key": "label", "label": "動画", "tone": "success", "mark": "※"},
        ),
        caption="四枚を静止カードに並べた。螺旋の再生は書かない。theme: auto は Pages 側。",
        tags=("フレネル", "強度", "静止投影"),
    )


def sample_vs_closed_compare(res: dict | None = None) -> list:
    data = res if res is not None else simulate_fresnel_diffraction()
    row = next(item for item in data["rows"] if item["t"] == 0.0)
    return compare_records(
        title="離散標本と閉形式",
        caption="t=0。弦の長さから作った標本と SSIS の強度閉形式を比べる。",
        left={
            "label": "離散標本",
            "tone": "info",
            "verdict": "1/2 |chord|²",
            "metrics": {"I": row["sample_intensity"], "t": row["t"]},
        },
        right={
            "label": "SSIS 閉形式",
            "tone": "success",
            "verdict": "照合",
            "metrics": {"I": row["closed_intensity"], "誤差": row["abs_error"]},
        },
    )


def fresnel_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else simulate_fresnel_diffraction()
    edge = next(item for item in data["rows"] if item["t"] == 0.0)
    peak_row = min(data["rows"], key=lambda item: abs(item["t"] - data["peak_t"]))
    far = data["rows"][-1]
    return state_frames_records(
        {
            "t=0": {
                "I": edge["closed_intensity"],
                "標本": edge["sample_intensity"],
                "動画峰": data["video_first_peak_label"],
            },
            "峰付近": {
                "I": peak_row["closed_intensity"],
                "標本": peak_row["sample_intensity"],
                "動画峰": data["video_first_peak_label"],
            },
            "t=8": {
                "I": far["closed_intensity"],
                "標本": far["sample_intensity"],
                "動画峰": data["video_first_peak_label"],
            },
        },
        title="フレネル強度の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def fresnel_residual_bento(res: dict | None = None) -> list:
    data = res if res is not None else simulate_fresnel_diffraction()
    cases = {
        "受入": [{
            "step": 0,
            "intensity_err": data["max_intensity_error"],
            "edge": data["shadow_edge_intensity"],
            "peak_label": data["peak_vs_video_label"],
        }],
    }
    panels = (
        {"id": "err", "y": "intensity_err", "label": "最大 |標本−閉形式|", "unit": "", "tone": "accent"},
        {"id": "edge", "y": "edge", "label": "影の縁 I", "unit": ""},
        {"id": "peak", "y": "peak_label", "label": "|峰 − 動画 1.37|", "unit": ""},
    )
    return bento_records(cases, title="フレネル受入の残差", panels=panels, columns=3)
