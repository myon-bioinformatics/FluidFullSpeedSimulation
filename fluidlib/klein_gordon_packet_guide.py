"""Still projections for Klein-Gordon packet acceptance (no animation).

Maps the massive vs massless dispersion demo to portable rich-Markdown
records: lesson frames, numbered card-board stages, m=0 vs m>0 compare,
numeric state frames, and a residual checklist. Drawing stays with
DRAgoWing / ascii_artist.
"""

from __future__ import annotations

from fluidlib.klein_gordon_packet_sim import (
    compare_massless_vs_massive,
    simulate_klein_gordon_packet,
)
from fluidlib.timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

KG_STEPS = {
    "01 分散関係": (
        "ω² = c² k² + (m c² / ℏ)²",
        "閉形式の正本は SSIS klein_gordon_reference。",
    ),
    "02 位相速度": (
        "v_p = ω / k",
        "質量ありでは |v_p| > c になり得る（超光速情報ではない）。",
    ),
    "03 群速度": (
        "v_g = dω/dk = c² k / ω",
        "包絡の重心はこの速さで動く。",
    ),
    "04 積の恒等式": (
        "v_p · v_g = c²",
        "ツイート例では ≈0.71c と ≈1.41c（積は c²）。",
    ),
    "05 分散の有無": (
        "m=0 は光円錐・形が保たれる / m>0 は広がる",
        "離散受入はスペクトル位相進化のみ（PDE ソルバなし）。",
    ),
}


def kg_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped Klein-Gordon dispersion lesson (no Motion carousel)."""
    return lesson_frames_records(
        KG_STEPS, title="Klein-Gordon 波束の分散", guide=guide, tabs=tabs)


def kg_stages_board() -> list:
    """Numbered construction poster matching the teaching beats."""
    cards = (
        {
            "id": "dispersion",
            "title": "分散関係",
            "badge": "ω(k)",
            "lines": [
                "ω² = c²k² + (mc²/ℏ)²",
                "SSIS 閉形式",
                {"text": "場の方程式は解かない", "tone": "tip"},
            ],
        },
        {
            "id": "phase",
            "title": "位相速度",
            "badge": "v_p",
            "lines": [
                "v_p = ω/k",
                "m>0 では |v_p|>c 可",
                {"text": "クレストの速さ", "tone": "tip"},
            ],
        },
        {
            "id": "group",
            "title": "群速度",
            "badge": "v_g",
            "lines": [
                "v_g = c² k / ω",
                "包絡・重心の速さ",
                {"text": "情報はこれ以下", "tone": "tip"},
            ],
        },
        {
            "id": "product",
            "title": "積 = c²",
            "badge": "恒等",
            "badge_tone": "success",
            "lines": [
                "v_p · v_g = c²",
                "≈0.71c × ≈1.41c",
                {"text": "ツイート例と一致", "tone": "tip"},
            ],
        },
        {
            "id": "spread",
            "title": "広がり",
            "badge": "m",
            "lines": [
                "m=0: 形が固定",
                "m>0: 幅が増える",
                {"text": "静止コマで対比", "tone": "tip"},
            ],
        },
    )
    return card_board_records(
        title="Klein-Gordon 波束のつくりかた",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "vp", "label": "位相速度", "tone": "info", "mark": "vp"},
            {"key": "vg", "label": "群速度", "tone": "warning", "mark": "vg"},
            {"key": "c", "label": "光速度", "tone": "success", "mark": "c"},
        ),
        groups=(
            {"label": "式", "ids": ("dispersion", "phase", "group")},
            {"label": "帰結", "ids": ("product", "spread")},
        ),
        caption="動画の段階を静止カードに並べた。波束の中割りや再生ループは書かない。",
        tags=("Klein-Gordon", "分散", "波束"),
    )


def mass_compare(res: dict | None = None) -> list:
    """m=0 nondispersive vs m>0 spreading (no swipe morph)."""
    data = res if res is not None else compare_massless_vs_massive(sample_count=0)
    left = data["massless"]
    right = data["massive"]
    return compare_records(
        title="m=0 と m>0 の波束",
        caption="質量なしは光円錐・形が保たれ、質量ありは広がって v_p·v_g=c²。",
        left={
            "label": "m = 0",
            "tone": "info",
            "verdict": "非分散・光円錐",
            "metrics": {
                "vg/c": round(left["group_velocity"] / left["c"], 4),
                "vp/c": round(left["phase_velocity"] / left["c"], 4),
                "幅の増加": round(left["width_growth"], 4),
            },
        },
        right={
            "label": "m > 0",
            "tone": "warning",
            "verdict": "分散・広がる",
            "metrics": {
                "vg/c": round(right["group_velocity"] / right["c"], 4),
                "vp/c": round(right["phase_velocity"] / right["c"], 4),
                "幅の増加": round(right["width_growth"], 4),
            },
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of acceptance residuals (shared checklist keys)."""
    data = res if res is not None else compare_massless_vs_massive(sample_count=5)
    massive = data["massive"]
    massless = data["massless"]
    tweet = data["tweet"]
    states = {
        "閉形式": {
            "vg/c": round(tweet["group_over_c"], 6),
            "vp/c": round(tweet["phase_over_c"], 6),
            "|vp·vg−c²|": round(massive["product_error"], 12),
            "幅の増加": round(0.0, 6),
        },
        "m>0 離散": {
            "vg/c": round(massive["measured_group_speed"] / massive["c"], 6),
            "vp/c": round(massive["phase_velocity"] / massive["c"], 6),
            "|vp·vg−c²|": round(massive["product_error"], 12),
            "幅の増加": round(massive["width_growth"], 6),
        },
        "m=0 離散": {
            "vg/c": round(massless["measured_group_speed"] / massless["c"], 6),
            "vp/c": round(massless["phase_velocity"] / massless["c"], 6),
            "|vp·vg−c²|": round(massless["product_error"], 12),
            "幅の増加": round(massless["width_growth"], 6),
        },
    }
    return state_frames_records(
        states, title="Klein-Gordon 観測", unit="", guide=True, body="checklist")


def residual_bento(res: dict | None = None) -> list:
    """One-instant residual cards (bento) instead of a live metric strip."""
    data = res if res is not None else compare_massless_vs_massive(sample_count=0)
    massive = data["massive"]
    massless = data["massless"]
    # One shared observation step so bento_records can pick the last index.
    cases = {
        "m>0": [{
            "step": 0,
            "product_err": massive["product_error"],
            "vg_err": massive["group_speed_error"],
            "width_growth": massive["width_growth"],
        }],
        "m=0": [{
            "step": 0,
            "product_err": massless["product_error"],
            "vg_err": massless["group_speed_error"],
            "width_growth": massless["width_growth"],
        }],
    }
    panels = (
        {"id": "product", "y": "product_err", "label": "|vp·vg−c²|", "unit": "", "tone": "accent"},
        {"id": "vg", "y": "vg_err", "label": "|⟨v⟩−vg|", "unit": ""},
        {"id": "spread", "y": "width_growth", "label": "幅の増加", "unit": ""},
    )
    return bento_records(cases, title="残差チェックリスト", panels=panels, columns=3)


def history_frames(res: dict | None = None) -> list:
    """Endpoint / mid samples as state frames from one massive run."""
    data = res if res is not None else simulate_klein_gordon_packet(sample_count=4)
    samples = data["samples"] if data.get("samples") else data["history"]
    if len(samples) < 2:
        raise ValueError("need at least two packet samples for still frames")
    # At most 8 panels; keep shared metric keys.
    picked = samples[:4] if len(samples) >= 4 else samples
    states = {
        f"t={row['t']:.2f}": {
            "centroid": round(row["centroid_x"], 4),
            "width": round(row["rms_width"], 4),
            "peak_x": round(row["peak_x"], 4),
        }
        for row in picked
    }
    if len(states) < 2:
        raise ValueError("need at least two named states")
    return state_frames_records(
        states, title="波束の標本コマ", unit="", guide=True, body="checklist")
