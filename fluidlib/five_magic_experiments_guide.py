"""Still projections for five illustrative experiments (no animation)."""

from __future__ import annotations

from .five_magic_experiments_sim import observe_five_magic_experiments
from .timeline import (
    bento_records,
    card_board_records,
    compare_records,
    lesson_frames_records,
    state_frames_records,
)

LESSON_STEPS = {
    "01 戻る波": (
        "OUTWARD、VERTICAL JOLT、REFOCUSING",
        "縦の衝撃が波の一部を源へ戻す。波速は印刷されていない。",
    ),
    "02 持ち上がる結晶": (
        "NaCl · TIME-LAPSE",
        "塩水が蒸発すると小さな結晶が下に育ち立方体を持ち上げる。成長速度は印刷されていない。",
    ),
    "03 波打つ裂け目": (
        "道具は真っすぐ進む",
        "裂け目は左右に蛇行する。波長は印刷されていない。",
    ),
    "04 落下鎖": (
        "落下中 F = 3Mg·x/L、静止 F = Mg",
        "既存の falling_chain_sim を再利用する。1.59 Mg と 1.00 Mg は動画ラベル。",
    ),
    "05 遅れて弾ける": (
        "RELAXING のあと RELEASED",
        "ゴム殻がゆっくり緩み、突然戻る。遅れの数値は印刷されていない。",
    ),
}


def five_lesson_records(*, guide: bool = True, tabs: bool = False) -> list:
    return lesson_frames_records(
        LESSON_STEPS, title="魔法のように見える五つの実験（静止）", guide=guide, tabs=tabs)


def five_stages_board() -> list:
    cards = (
        {
            "id": "waves",
            "title": "戻る波",
            "badge": "波",
            "lines": ["OUTWARD", "VERTICAL JOLT", {"text": "REFOCUSING", "tone": "tip"}],
        },
        {
            "id": "crystal",
            "title": "持ち上がる結晶",
            "badge": "NaCl",
            "lines": ["TIME-LAPSE", "脚が立方体を持ち上げる", {"text": "速度は印刷なし", "tone": "tip"}],
        },
        {
            "id": "tear",
            "title": "波打つ裂け目",
            "badge": "裂け",
            "lines": ["道具は直進", "裂け目は左右へ", {"text": "波長は印刷なし", "tone": "tip"}],
        },
        {
            "id": "chain",
            "title": "落下鎖",
            "badge": "3Mg",
            "lines": ["F = 3Mg·x/L", "静止は Mg", {"text": "既存シムを再利用", "tone": "tip"}],
        },
        {
            "id": "snap",
            "title": "遅れて弾ける",
            "badge": "殻",
            "lines": ["RELAXING", "RELEASED", {"text": "遅れは印刷なし", "tone": "tip"}],
        },
    )
    return card_board_records(
        title="五つの実験の静止カード",
        cards=cards,
        columns=3,
        numbered=True,
        legend=(
            {"key": "label", "label": "動画ラベル", "tone": "info", "mark": "※"},
            {"key": "model", "label": "模型", "tone": "success", "mark": "M"},
        ),
        caption=" Illustrative models · Time scales vary by experiment。測っていない量は置かない。".strip(),
        footer="theme: auto は Pages 側。GIF 系列は書かない。",
        tags=("実験", "静止投影", "落下鎖"),
    )


def falling_vs_rest_compare(res: dict | None = None) -> list:
    data = res if res is not None else observe_five_magic_experiments()
    return compare_records(
        title="落下中と静止の秤",
        caption="左の 1.59 Mg と右の 1.00 Mg は動画ラベル。離散模型のピークは約 3M、時間平均は約 1M。",
        left={
            "label": "動画ラベル 落下中",
            "tone": "warning",
            "verdict": "1.59 Mg は表示",
            "metrics": {
                "動画ラベル": data["video_falling_mg"],
                "閉形式ピーク": data["closed_peak_scale_mass_kg"],
                "離散ピーク": data["discrete_peak_scale_mass_kg"],
            },
        },
        right={
            "label": "動画ラベル 静止",
            "tone": "success",
            "verdict": "1.00 Mg は表示",
            "metrics": {
                "動画ラベル": data["video_rest_mg"],
                "閉形式静止": data["closed_rest_scale_mass_kg"],
                "離散平均": data["discrete_mean_scale_mass_kg"],
            },
        },
    )


def five_table_frames(res: dict | None = None) -> list:
    data = res if res is not None else observe_five_magic_experiments()
    return state_frames_records(
        {
            "落下中閉形式": {
                "閉形式質量": data["closed_peak_scale_mass_kg"],
                "模型質量": data["discrete_peak_scale_mass_kg"],
                "動画ラベル": data["video_falling_mg"],
            },
            "静止閉形式": {
                "閉形式質量": data["closed_rest_scale_mass_kg"],
                "模型質量": data["discrete_mean_scale_mass_kg"],
                "動画ラベル": data["video_rest_mg"],
            },
        },
        title="落下鎖の静止表",
        unit="",
        guide=True,
        body="checklist",
    )


def five_label_bento(res: dict | None = None) -> list:
    data = res if res is not None else observe_five_magic_experiments()
    cases = {
        "ラベル": [{
            "step": 0,
            "video_fall": data["video_falling_mg"],
            "video_rest": data["video_rest_mg"],
            "peak": data["discrete_peak_scale_mass_kg"],
        }],
    }
    panels = (
        {"id": "fall", "y": "video_fall", "label": "動画 1.59 Mg", "unit": "Mg", "tone": "accent"},
        {"id": "rest", "y": "video_rest", "label": "動画 1.00 Mg", "unit": "Mg"},
        {"id": "peak", "y": "peak", "label": "離散ピーク質量", "unit": "kg"},
    )
    return bento_records(cases, title="動画ラベルと離散ピーク", panels=panels, columns=3)
