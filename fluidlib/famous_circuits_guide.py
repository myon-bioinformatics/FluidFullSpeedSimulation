"""Still projections for Famous Circuits teaching slices (no 3D board)."""

from __future__ import annotations

from .famous_circuits_sim import simulate_famous_circuit_cases
from .timeline import card_board_records, lesson_frames_records, state_frames_records

CIRCUIT_CARDS = (
    {
        "id": "wheatstone",
        "title": "Wheatstone bridge",
        "badge": "平衡",
        "lines": [
            "二分岐の分圧差がブリッジ電圧",
            "R1/R2 = R3/R4 で V_bridge = 0",
            {"text": "代数は Aoi Kirchhoff", "tone": "tip"},
        ],
    },
    {
        "id": "rectifier",
        "title": "Bridge rectifier",
        "badge": "整流",
        "lines": [
            "理想全波 |V| − V_f",
            "極性を入れても同じ出力側",
            {"text": "閉形式は SSIS 参照", "tone": "tip"},
        ],
    },
    {
        "id": "rlc",
        "title": "RLC / 555 系",
        "badge": "過渡",
        "lines": [
            "既存 RLC 離散受入を再利用",
            "発振器の物理閉形式は SSIS",
            {"text": "fluidlib/rlc_circuit_sim.py", "tone": "tip"},
        ],
    },
    {
        "id": "cmos",
        "title": "CMOS / flip-flop",
        "badge": "論理",
        "lines": [
            "離散状態の 0/1 を並置",
            "連続半導体モデルは SSIS",
            {"text": "アニメなしの state_frames", "tone": "tip"},
        ],
    },
)


def circuits_board(*, columns: int = 2) -> list:
    return card_board_records(
        title="Famous Circuits の四枚（静止）",
        cards=CIRCUIT_CARDS,
        columns=columns,
        numbered=True,
        caption="3D ボードの代わりに番号付きカード。手で回すノブは書かない。",
        tags=("回路", "Famous Circuits"),
    )


def circuits_lesson_frames() -> list:
    return lesson_frames_records(
        {
            "01 物語": (
                "名前の付いた回路の役割を一文で残す",
                "Wheatstone・整流・RLC・論理の四系統",
            ),
            "02 四段": (
                "定義 → 平衡条件 → 観測量 → 受入",
                "Famous Circuits の four steps を静止コマに写す",
            ),
            "03 課題": (
                "平衡を崩して V_bridge ≠ 0 を見る",
                "整流は正負入力で同じ |V| 側",
            ),
            "04 確認": (
                "電流合計と質量／電荷の保存を数値で見る",
                "数学命題は Aoi、閉形式は SSIS",
            ),
        },
        title="Famous Circuits レッスン",
        guide=True,
    )


def circuit_state_frames(cases: dict | None = None) -> list:
    data = cases if cases is not None else simulate_famous_circuit_cases()
    packs = []
    packs.extend(state_frames_records(
        {
            "平衡": {
                "V_bridge": round(data["wheatstone"]["平衡"]["v_bridge_v"], 12),
                "I_total": round(data["wheatstone"]["平衡"]["i_total_a"], 6),
                "比誤差": round(data["wheatstone"]["平衡"]["balance_ratio_error"], 12),
            },
            "不平衡": {
                "V_bridge": round(data["wheatstone"]["不平衡"]["v_bridge_v"], 6),
                "I_total": round(data["wheatstone"]["不平衡"]["i_total_a"], 6),
                "比誤差": round(data["wheatstone"]["不平衡"]["balance_ratio_error"], 6),
            },
        },
        title="Wheatstone の端点",
        unit="",
        guide=True,
    ))
    packs.extend(state_frames_records(
        {
            "正入力": {
                "Vin": round(data["rectifier"]["正入力"]["v_in_v"], 4),
                "Vout": round(data["rectifier"]["正入力"]["v_out_v"], 4),
            },
            "負入力": {
                "Vin": round(data["rectifier"]["負入力"]["v_in_v"], 4),
                "Vout": round(data["rectifier"]["負入力"]["v_out_v"], 4),
            },
        },
        title="理想整流の端点",
        unit="",
        guide=True,
    ))
    return packs
