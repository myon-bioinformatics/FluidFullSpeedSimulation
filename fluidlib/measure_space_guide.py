"""Still projection of the measure-space construction lesson (no animation).

Outer measure is evaluated from above: covers contain the set, so covering
sums are upper bounds and the outer measure is their infimum.
"""

from fluidlib.timeline import lesson_frames_records

# Hand-stepped lesson copy. STEP 06 uses 上から (author correction vs. 下から).
MEASURE_SPACE_STEPS = {
    "01 素朴な測度": (
        "μ(A) ≥ 0",
        "対象に 0 以上の数を割り当てれば、それはもう「測度」です。",
    ),
    "02 有限加法性": (
        "A ∩ B = ∅ のとき μ(A ∪ B) = μ(A) + μ(B)",
        "重ならない集合を合わせたとき、大きさが足し算になるルールを入れます。",
    ),
    "03 完全加法性": (
        "μ(⋃ A_n) = Σ μ(A_n)（交わらない可算個）",
        "可算無限個に分けても合計が一致する「完全加法性」を考えます。",
    ),
    "04 選択公理のパラドックス": (
        "すべての集合に完全加法性を押し付けると破綻しうる（1 = 2）",
        "そこで、測れる対象を制限します。",
    ),
    "05 σ-加法族": (
        "X ∈ F / A ∈ F ⇒ Aᶜ ∈ F / 可算和で閉じる",
        "測れる集合のリストが「σ-加法族」です。",
    ),
    "06 外測度": (
        "μ*(A) = inf { Σ |I_k| : A ⊆ ⋃ I_k }",
        "どんな図形も外から箱で覆い、被覆和の下限で上から評価します。",
        "被覆は常に集合を含むので上界側。inf は上からの最良評価です。",
        "足し算の「＝」を「≤」（劣加法性）に緩めます。",
    ),
    "07 カラテオドリ可測": (
        "μ*(E) = μ*(E ∩ A) + μ*(E ∩ Aᶜ)",
        "どんな集合も誤差なく真っ二つに切れる集合だけを選抜します。",
        "選ばれた集合は σ-加法族になり、完全加法性が復活します。",
    ),
    "完了 測度空間": (
        "(X, F, μ)",
        "現代の積分論と確率論を支える「測度空間」です。",
    ),
}

OUTER_MEASURE_STEP = "06 外測度"


def measure_space_guide_records(*, guide: bool = True, tabs: bool = False) -> list:
    """Return portable ``frames`` for the measure-space lesson (hand-stepped)."""
    return lesson_frames_records(
        MEASURE_SPACE_STEPS, title="測度空間をつくる", guide=guide, tabs=tabs)


def outer_measure_lines() -> tuple[str, ...]:
    """Lesson lines for the outer-measure step (always evaluated from above)."""
    return MEASURE_SPACE_STEPS[OUTER_MEASURE_STEP]
