"""Discrete wavefront emission-and-arrival simulation for the acoustic Doppler effect."""

import math
from typing import Any


def _validate_finite(value: Any, name: str, *, positive: bool = False, nonnegative: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite real number")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{name} must be finite")
    if positive and out <= 0.0:
        raise ValueError(f"{name} must be > 0")
    if nonnegative and out < 0.0:
        raise ValueError(f"{name} must be >= 0")
    return out


def _validate_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _validate_nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a non-negative integer")
    return value


def _sample_indices(steps: int, sample_count: int) -> set[int]:
    if sample_count <= 0:
        return set()
    if sample_count == 1:
        return {steps}
    return {round(i * steps / (sample_count - 1)) for i in range(sample_count)}


def simulate_doppler_wavefronts(
    num_pulses: int = 20,
    *,
    source_freq_hz: float = 440.0,
    sound_speed_mps: float = 340.0,
    v_observer_mps: float = 10.0,
    v_source_mps: float = 20.0,
    initial_gap_m: float = 100.0,
    sample_count: int = 0,
) -> dict[str, Any]:
    """Emit discrete wavefronts from moving source and compute arrival times at moving observer."""
    n_pulses = _validate_positive_int(num_pulses, "num_pulses")
    if n_pulses < 2:
        raise ValueError("num_pulses must be >= 2")
    f0 = _validate_finite(source_freq_hz, "source_freq_hz", positive=True)
    cs = _validate_finite(sound_speed_mps, "sound_speed_mps", positive=True)
    vo = _validate_finite(v_observer_mps, "v_observer_mps")
    vs = _validate_finite(v_source_mps, "v_source_mps")
    if abs(vs) >= cs:
        raise ValueError("|v_source_mps| must be < sound_speed_mps")
    if abs(vo) >= cs:
        raise ValueError("|v_observer_mps| must be < sound_speed_mps")
    d0 = _validate_finite(initial_gap_m, "initial_gap_m", positive=True)
    n_samples = _validate_nonnegative_int(sample_count, "sample_count")

    t0_period = 1.0 / f0
    arrivals: list[float] = []
    sample_idx = _sample_indices(n_pulses - 1, n_samples)
    samples: list[dict[str, float]] = []

    for k in range(n_pulses):
        t_emit = k * t0_period
        x_emit = vs * t_emit
        t_arr = (d0 - x_emit + cs * t_emit) / (cs + vo)
        arrivals.append(t_arr)
        if k in sample_idx:
            samples.append(
                {
                    "pulse_index": float(k),
                    "t_emit_s": t_emit,
                    "t_arrival_s": t_arr,
                }
            )

    dt_obs = (arrivals[-1] - arrivals[0]) / (n_pulses - 1)
    f_obs = 1.0 / dt_obs

    return {
        "num_pulses": n_pulses,
        "observed_period_s": dt_obs,
        "observed_freq_hz": f_obs,
        "first_arrival_s": arrivals[0],
        "last_arrival_s": arrivals[-1],
        "samples": samples,
    }
