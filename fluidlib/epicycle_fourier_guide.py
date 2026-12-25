"""Still projections for epicycle reconstruction (no animation)."""

from __future__ import annotations

from fluidlib.epicycle_fourier_sim import simulate_epicycle_fourier
from fluidlib.timeline import compare_records, lesson_frames_records, state_frames_records


LESSON_STEPS = {
    "01 二つの円": (
        "地心から見た火星は、地球の円と火星の円の差",
        "衝の近くでは経度が戻る",
    ),
    "02 等速円運動": (
        "一つの円は半径と角速度が一定",
        "重ねた円は有限のフーリエ和",
    ),
    "03 星の再現": (
        "係数の大きい円から足す",
        "円を足すほどRMS誤差が減る",
    ),
    "04 静止": (
        "円の回転は再生しない",
        "残すのはずれと逆行の標本",
    ),
}


def lesson_records() -> list:
    return lesson_frames_records(LESSON_STEPS, title="周転円と星の再現", guide=True)


def numeric_frames(result: dict | None = None) -> list:
    data = result if result is not None else simulate_epicycle_fourier()
    return state_frames_records(
        {
            "円 2": {"RMS誤差": data["rms_two"]},
            "円 8": {"RMS誤差": data["rms_eight"]},
            "円 32": {"RMS誤差": data["rms_thirty_two"]},
        },
        title="星の二乗平均平方根誤差（RMS）",
        unit="",
        guide=True,
    )


def compare(result: dict | None = None) -> list:
    data = result if result is not None else simulate_epicycle_fourier()
    return compare_records(
        title="円を足した星",
        left={
            "label": "円 2",
            "metrics": {"RMS誤差": data["rms_two"]},
            "verdict": "accept" if data["error_falls"] else "reject",
        },
        right={
            "label": "円 32",
            "metrics": {"RMS誤差": data["rms_thirty_two"]},
            "verdict": "accept" if data["error_falls"] else "reject",
        },
        caption="円を足すと星の二乗平均平方根誤差（RMS）が減ることを受け入れる。",
    )
