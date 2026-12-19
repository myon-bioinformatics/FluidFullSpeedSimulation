"""Still projections for the finite-magazine belt launcher short (no animation).

Maps load / motor / inverted-slope trigger / empty / jam to portable
rich-Markdown records. Theme follows Pages ``theme: auto``. Drawing stays with
DRAgoWing / ascii_artist. ``link_chain`` is a snake kinematic chain and is not
an ammo belt.
"""

from __future__ import annotations

from .belt_launcher_sim import simulate_belt_launcher
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

STAGE_STEPS = {
    "01 装填": (
        "傾斜マガジンに有限個の弾を載せる",
        "タイトルの無限連射ではなく、載った数だけ撃てる。",
    ),
    "02 モータ": (
        "手回し不要。ベルトが等間隔で発射機を運ぶ",
        "隣り合う発射の遅れは一定の T。",
    ),
    "03 逆勾配トリガ": (
        "逆さの斜面が各発射機のばねを外す",
        "1 発のエネルギーと飛距離はばね発射の離散受入を使う。",
    ),
    "04 空倉": (
        "マガジンが空になると以後の発射は増えない",
        "fired + remaining = magazine が格子上で残る。",
    ),
    "05 詰まり": (
        "急な送りは給弾を止めるか飛ばす",
        "巻き戻しの散乱は静止の詰まりゲートとして残す。",
    ),
}

LESSON_STEPS = {
    "01 有限弾倉": (
        "傾斜レールの灰色弾は数えられる",
        "無限連射の主張を、空倉後の fired 頭打ちで否定する。",
    ),
    "02 モータ送り": (
        "ベルト速さ v = ω r",
        "周期 T = pitch / v。手回しは要らない。",
    ),
    "03 等遅延": (
        "発射時刻 t_k = t0 + k T",
        "既存格子点だけで遅れ T を受入。中割はしない。",
    ),
    "04 保存": (
        "fired + remaining + jammed = magazine",
        "空倉では remaining=0、fired=magazine。",
    ),
    "05 詰まり": (
        "送り角が許容より急なら給弾しない",
        "fired は増えず、残弾はマガジンに残る。",
    ),
}


def belt_launcher_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Hand-stepped acceptance frames (no Motion carousel; ≤8 steps)."""
    return lesson_frames_records(
        LESSON_STEPS, title="発射機ベルト（静止）", guide=guide, tabs=tabs)


def belt_launcher_stages_board() -> list:
    """Numbered construction poster for the belt-launcher mechanism."""
    cards = (
        {
            "id": "load",
            "title": "装填",
            "badge": "弾倉",
            "lines": ["傾斜マガジン", "有限個の弾", {"text": "無限ではない", "tone": "tip"}],
        },
        {
            "id": "motor",
            "title": "モータ",
            "badge": "駆動",
            "lines": ["手回し不要", "等間隔ベルト", {"text": "遅れ T", "tone": "tip"}],
        },
        {
            "id": "trigger",
            "title": "逆勾配トリガ",
            "badge": "発射",
            "lines": ["逆さの斜面", "ばねを外す", {"text": "1 発の飛距離", "tone": "tip"}],
        },
        {
            "id": "empty",
            "title": "空倉",
            "badge": "停止",
            "badge_tone": "warning",
            "lines": ["remaining = 0", "以後 fired 一定", {"text": "有限", "tone": "tip"}],
        },
        {
            "id": "jam",
            "title": "詰まり",
            "badge": "ゲート",
            "badge_tone": "warning",
            "lines": ["急な送り", "給弾を止める", {"text": "巻き戻しの散乱", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="無限連射マシンの機構段階",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "feed", "label": "給弾", "tone": "info", "mark": "装"},
            {"key": "fire", "label": "発射", "tone": "success", "mark": "射"},
            {"key": "stop", "label": "停止・詰まり", "tone": "warning", "mark": "止"},
        ),
        groups=(
            {"label": "送り", "ids": ("load", "motor")},
            {"label": "発射", "ids": ("trigger",)},
            {"label": "終わり", "ids": ("empty", "jam")},
        ),
        caption="段階を静止カードに並べた。GIF 系列や再生ループは書かない。theme: auto は Pages 側。",
        tags=("発射機ベルト", "静止投影", "保存則"),
    )


def finite_vs_infinite_compare(res: dict | None = None) -> list:
    """Finite magazine vs the short's infinite-fire claim (no swipe morph)."""
    data = res if res is not None else simulate_belt_launcher(sample_count=0)
    return compare_records(
        title="有限マガジンと無限連射の主張",
        caption="空倉後もベルトは回れるが、発射数は magazine で止まる。",
        left={
            "label": "有限マガジン",
            "tone": "info",
            "verdict": "fired = magazine",
            "metrics": {
                "fired": data["fired_final"],
                "remaining": data["remaining_final"],
                "magazine": data["magazine"],
            },
        },
        right={
            "label": "無限連射の主張",
            "tone": "warning",
            "verdict": "成立しない",
            "metrics": {
                "claimed_fired": data["claimed_infinite_fired"],
                "extra": data["claimed_infinite_fired"] - data["magazine"],
                "magazine": data["magazine"],
            },
        },
    )


def numeric_frames(res: dict | None = None) -> list:
    """Guide frames of acceptance metrics (shared checklist keys)."""
    data = res if res is not None else simulate_belt_launcher(sample_count=5)
    shared = {
        "magazine": data["magazine"],
        "fired": data["fired_final"],
        "remaining": data["remaining_final"],
        "T_s": round(data["shot_period_s"], 12),
        "保存誤差": data["max_conservation_error"],
        "空倉後の追加発射": data["extra_shots_after_empty"],
    }
    jammed_fired = 0 if data["jam_fired_final"] is None else data["jam_fired_final"]
    states = {
        "満載": {
            "magazine": data["magazine"],
            "fired": 0,
            "remaining": data["magazine"],
            "T_s": round(data["shot_period_s"], 12),
            "保存誤差": 0,
            "空倉後の追加発射": 0,
        },
        "空倉": dict(shared),
        "詰まり": {
            "magazine": data["magazine"],
            "fired": jammed_fired,
            "remaining": data["magazine"] if data["jam_remaining_final"] is None else data["jam_remaining_final"],
            "T_s": round(data["shot_period_s"], 12),
            "保存誤差": data["jam_conservation_error"],
            "空倉後の追加発射": 0,
        },
    }
    return state_frames_records(
        states, title="発射機ベルトの観測", unit="", guide=True, body="checklist")


def conservation_bento(res: dict | None = None) -> list:
    """Still bento of conservation and delay at the last sample."""
    data = res if res is not None else simulate_belt_launcher(sample_count=8)
    cases = {
        "有限": [
            {
                "step": 0,
                "fired": 0.0,
                "remaining": float(data["magazine"]),
                "jammed": 0.0,
                "T_s": data["shot_period_s"],
            },
            {
                "step": 1,
                "fired": float(data["fired_final"]),
                "remaining": float(data["remaining_final"]),
                "jammed": float(data["jammed_final"]),
                "T_s": data["shot_period_s"],
            },
        ]
    }
    return bento_records(
        cases,
        title="保存と遅れ（最終標本）",
        panels=(
            {"id": "fired", "y": "fired", "label": "発射済", "unit": "発"},
            {"id": "remaining", "y": "remaining", "label": "残弾", "unit": "発"},
            {"id": "jammed", "y": "jammed", "label": "詰まり", "unit": "発"},
            {"id": "delay", "y": "T_s", "label": "遅れ T", "unit": "s"},
        ),
        pick=1,
        columns=4,
    )
