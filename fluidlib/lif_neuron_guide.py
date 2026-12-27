"""Still projections for discrete LIF membrane samples (no animation)."""

from __future__ import annotations

from .lif_neuron_sim import simulate_lif_neuron
from .timeline import lesson_frames_records, state_frames_records


def neuron_lesson_frames() -> list:
    """Four-step lesson: bio ODE vs artificial sigmoid ownership."""
    return lesson_frames_records(
        {
            "01 漏れ積分": (
                "τ_m dV/dt = -(V - V_r) + R I",
                "閾値で発火しリセットする（離散オイラー）",
            ),
            "02 閾値とリセット": (
                "V が V_th に達したら V_reset へ戻す",
                "閉形式の膜電位は SSIS の LIF 参照",
            ),
            "03 人工ニューロン": (
                "z = Σ w_i x_i + b、y = σ(z)",
                "シグモイド恒等式は Aoi の数学命題",
            ),
            "04 役割分担": (
                "数学 → Aoi / 閉形式 → SSIS / 離散受入 → FFSS",
                "3D ボードやアニメ再生は置かない",
            ),
        },
        title="生体と人工のニューロン",
        guide=True,
    )


def lif_sample_frames(result: dict | None = None) -> list:
    """Endpoint-ish samples as state frames (first / mid / last if available)."""
    data = result if result is not None else simulate_lif_neuron()
    samples = data["samples"]
    if len(samples) < 2:
        raise ValueError("need at least two LIF samples for still frames")
    first = samples[0]
    last = samples[-1]
    return state_frames_records(
        {
            "開始": {
                "t / s": round(first["time_s"], 6),
                "膜電位 / V": round(first["voltage_v"], 6),
                "spikes": int(first["spike_count"]),
            },
            "終了": {
                "t / s": round(last["time_s"], 6),
                "膜電位 / V": round(last["voltage_v"], 6),
                "spikes": int(last["spike_count"]),
            },
        },
        title="LIF 離散標本の端点",
        unit="",
        guide=True,
    )
