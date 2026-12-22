"""Publish still-projection docs for the two joint steps (no animation)."""
from __future__ import annotations

from pathlib import Path

from fluidlib.joint_step_guide import LESSON_STEPS, joint_lesson_records, joint_state_frames
from fluidlib.joint_step_sim import simulate_joint_step

DOC = Path(__file__).resolve().parents[1] / "docs/joint-step.md"


def observations():
    return simulate_joint_step()


def table_rows(res: dict) -> list[str]:
    under = res["underdamped"]
    critical = res["critical"]
    return [
        f"| 不足減衰の山 | {under['peak_deg']:.12g} |",
        f"| 不足減衰の初回到達 | {under['first_band_entry_s']:.12g} |",
        f"| 不足減衰の整定 | {under['settling_time_s']:.12g} |",
        f"| 不足減衰の閉形式との最大差 | {under['max_closed_form_error_deg']:.12g} |",
        f"| 臨界減衰の山 | {critical['peak_deg']:.12g} |",
        f"| 臨界減衰の整定 | {critical['settling_time_s']:.12g} |",
        f"| 臨界減衰の閉形式との最大差 | {critical['max_closed_form_error_deg']:.12g} |",
        f"| 不足減衰の方が先に帯へ入るか | {str(res['underdamped_arrives_sooner']).lower()} |",
        f"| 不足減衰の方が遅く整定するか | {str(res['underdamped_settles_later']).lower()} |",
        f"| 臨界減衰に行き過ぎがないか | {str(res['critical_has_no_overshoot']).lower()} |",
        f"| アニメーションしたか | {str(res['animation_played']).lower()} |",
    ]


def report(source: str, res: dict) -> str:
    start, end = "<!-- errors -->", "<!-- /errors -->"
    before, rest = source.split(start)
    _, after = rest.split(end)
    header = "| 検査 | 値 |\n|:---|---:|"
    body = "\n".join([header, *table_rows(res)])
    return before + start + "\n" + body + "\n" + end + after


def document(res: dict) -> str:
    steps = "\n".join(f"- **{label}**: " + " / ".join(body) for label, body in LESSON_STEPS.items())
    frames = joint_state_frames(res)
    lesson = joint_lesson_records()
    rows = "\n".join(table_rows(res))
    return f"""# 関節の二次ステップ（静止投影）

投稿 [Faster Doesn't Always Mean Better](https://x.com/ahm3dhub/status/2134931952440410349)
から、静止で検査できる主張だけを取る。二次のシミュレーションで、自然振動数は 10 rad/s。
不足減衰は `ζ = 0.3`、臨界減衰は `ζ = 1`。目標は 90 度、許容は ±2 度。
不足減衰は先に帯へ入るが、整定は遅い。腕の動画は再生しない。
閉形式の正本は SSIS `joint_step_reference`。積分は既存の RK4。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
{rows}
<!-- /errors -->

差は RK4 の離散化である。表示の 0.19 s、123.5 度、1.12 s、0.57 s は閉形式の丸め。

## 計算条件

- 0 度、角速度 0 から開始
- 2 秒、2000 ステップ
- 整定は ±2 度の帯に入り、その後も帯の外へ出ない時刻

### 四枚

{steps}

静止コマ: {frames[0]['frames']['title']}
手送り: {lesson[0]['frames']['title']}

[計算コード](../fluidlib/joint_step_sim.py)

## 再現手順

```sh
python -m scripts.joint_step
python -m unittest discover -s tests -p 'test_joint_step.py'
```
"""


if __name__ == "__main__":
    DOC.write_text(document(observations()), encoding="utf-8")
