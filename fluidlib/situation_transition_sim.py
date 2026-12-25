"""Discrete reproduction of three situation shorts: boot, LINE, and IC card.

Each short is a walk through declared states. A step is accepted only when it
is the declared successor. Delays add. The fiber hop uses the vendored
closed form ``τ = n L / c``. The IC card powers from Faraday's
``ε = −N dΦ/dt`` once the approach changes the flux. The fare uses the
printed example 1000 − 220 = 780.

Lengths, rates, thresholds, and the model seal are reproduction values.
The shorts print no fiber length, no refractive index, and no coil voltage.
The model seal is not Letter Sealing. The shorts print no timeline, so the
horizontal axis is the step count and the progress ``step / last`` is
dimensionless. A hop with a positive duration is also read as the rate
``1 / t``. This is a still walk, not an animation.
"""

from __future__ import annotations

from typing import Any

from .observation_axis import numbered_observations
from .simulation_inputs import validate_finite, validate_positive_int
from .ssis_fresnel_afir_bind import bind_ssis_submodule, load_ssis_reference, ssis_vendor_path

BOOT_ORDER = (
    "off",
    "power_signal",
    "rails_powered",
    "voltage_stable",
    "cpu_started",
    "firmware",
    "memory_ready",
    "logo",
    "ssd_to_memory",
    "os_handoff",
    "signed_in",
    "desktop",
)
LINE_ORDER = (
    "typed",
    "encoded",
    "sealed",
    "wifi_router",
    "optical_edge",
    "fiber",
    "routed",
    "line_server",
    "friend_wifi",
    "opened",
    "shown",
)
CARD_ORDER = (
    "away",
    "powered",
    "replied",
    "entry_written",
    "exit_tapped",
    "settled",
)

MESSAGE = "おはよう"
MODEL_KEY = b"model-seal"
MODEL_WIFI_BITRATE_BPS = 1_000_000.0
MODEL_WIFI_DELAY_S = 0.001
MODEL_ROUTE_DELAY_S = 0.002
MODEL_SERVER_DELAY_S = 0.005
MODEL_BOOT_BYTES = 8192
MODEL_BOOT_RATE_BPS = 2048.0
MODEL_CARD_TURNS = 4.0
MODEL_CARD_AREA_M2 = 0.002
MODEL_CARD_B_TESLA = 0.02
MODEL_CARD_DISTANCES_M = (0.08, 0.04, 0.02, 0.01)
MODEL_CARD_DT_S = 0.05
MODEL_CARD_THRESHOLD_V = 0.001
PRINTED_BALANCE = 1000
PRINTED_FARE = 220
PRINTED_REMAINING = 780


def _fiber():
    return load_ssis_reference("fiber_propagation")


def _faraday():
    bind_ssis_submodule(
        "maxwell_vacuum_reference",
        ssis_vendor_path("maxwell_vacuum_reference"),
        alias="ffss_ssis_maxwell_vacuum",
    )
    return load_ssis_reference("faraday_induction")


def model_seal(payload: bytes, key: bytes = MODEL_KEY) -> bytes:
    """Reversible model seal. Not Letter Sealing."""
    if not key:
        raise ValueError("model key must be nonempty")
    return bytes(byte ^ key[index % len(key)] for index, byte in enumerate(payload))


def _advance(order: tuple[str, ...], state: str, proposed: str) -> str:
    index = order.index(state)
    if index + 1 >= len(order) or order[index + 1] != proposed:
        raise ValueError(f"{proposed} is not the successor of {state}")
    return proposed


def _rate(delay_s: float) -> float | None:
    if delay_s <= 0.0:
        return None
    return 1.0 / delay_s


def _walk(order: tuple[str, ...], delays: dict[str, float]) -> list[dict[str, Any]]:
    """Advance one declared successor per step. Step is the axis when no clock is printed."""
    state = order[0]
    last = len(order) - 1
    elapsed = 0.0
    frames = [{
        "step": 0,
        "progress": 0.0,
        "state": state,
        "delay_s": 0.0,
        "rate_per_s": None,
        "elapsed_delay_s": elapsed,
    }]
    for step, nxt in enumerate(order[1:], start=1):
        state = _advance(order, state, nxt)
        delay = validate_finite(delays.get(state, 0.0), f"delay:{state}", nonnegative=True)
        elapsed += delay
        frames.append({
            "step": step,
            "progress": step / last,
            "state": state,
            "delay_s": delay,
            "rate_per_s": _rate(delay),
            "elapsed_delay_s": elapsed,
        })
    steps = [frame["step"] for frame in frames]
    if steps != list(range(len(order))):
        raise ValueError("walk stopped before the last declared step")
    return frames


def simulate_pc_boot(
    *,
    payload_bytes: int = MODEL_BOOT_BYTES,
    copy_rate_bytes_s: float = MODEL_BOOT_RATE_BPS,
    voltage_stable: bool = True,
) -> dict[str, Any]:
    """Walk the boot order. The SSD copy lasts ``bytes / rate``."""
    nbytes = validate_positive_int(payload_bytes, "payload_bytes")
    rate = validate_finite(copy_rate_bytes_s, "copy_rate_bytes_s", positive=True)
    if not voltage_stable:
        raise ValueError("CPU starts only after the voltage is stable")
    copy_s = nbytes / rate
    frames = _walk(BOOT_ORDER, {"ssd_to_memory": copy_s})
    states = [frame["state"] for frame in frames]
    return {
        "states": states,
        "frames": frames,
        "copy_s": copy_s,
        "logo_before_copy": states.index("logo") < states.index("ssd_to_memory"),
        "desktop_after_sign_in": states.index("signed_in") < states.index("desktop"),
        "axis": "step",
        "timeline_printed": False,
        "animation_played": False,
        "video_prints_timings": False,
    }


def simulate_line_message(
    *,
    text: str = MESSAGE,
    bitrate_bps: float = MODEL_WIFI_BITRATE_BPS,
) -> dict[str, Any]:
    """Walk one sealed message from the phone to the friend's screen."""
    if not isinstance(text, str) or not text:
        raise ValueError("text must be a nonempty string")
    rate = validate_finite(bitrate_bps, "bitrate_bps", positive=True)
    payload = text.encode("utf-8")
    sealed = model_seal(payload)
    fiber = _fiber()
    fiber_delay = float(fiber.model_fiber_delay_s())
    serialize_s = (len(payload) * 8) / rate
    delays = {
        "encoded": 0.0,
        "sealed": 0.0,
        "wifi_router": MODEL_WIFI_DELAY_S + serialize_s,
        "optical_edge": 0.0,
        "fiber": fiber_delay,
        "routed": MODEL_ROUTE_DELAY_S,
        "line_server": MODEL_SERVER_DELAY_S,
        "friend_wifi": MODEL_WIFI_DELAY_S + serialize_s,
        "opened": 0.0,
        "shown": 0.0,
    }
    frames = _walk(LINE_ORDER, delays)
    opened = model_seal(sealed).decode("utf-8")
    relay_view = sealed
    return {
        "states": [frame["state"] for frame in frames],
        "frames": frames,
        "fiber_delay_s": fiber_delay,
        "fiber_rate_per_s": float(fiber.model_fiber_rate_per_s()),
        "fiber_delay_closed_form_s": float(
            fiber.propagation_delay_s(fiber.MODEL_FIBER_LENGTH_M, fiber.MODEL_FIBER_INDEX)
        ),
        "serialize_s": serialize_s,
        "arrival_s": frames[-1]["elapsed_delay_s"],
        "axis": "step",
        "timeline_printed": False,
        "shown_text": opened,
        "relay_sees_plaintext": relay_view == payload,
        "round_trip": opened == text,
        "animation_played": False,
        "video_prints_fiber_length": False,
        "model_seal_is_letter_sealing": False,
    }


def _card_flux_samples() -> list[dict[str, float]]:
    ref = _faraday()
    samples = []
    for index, distance in enumerate(MODEL_CARD_DISTANCES_M):
        # Model coupling: closer cards see a stronger field. Not a measured gate field.
        field = MODEL_CARD_B_TESLA * (MODEL_CARD_DISTANCES_M[-1] / distance)
        flux = float(ref.uniform_flux(field, MODEL_CARD_AREA_M2, 0.0))
        samples.append({
            "step": index,
            "distance_m": distance,
            "flux_wb": flux,
            "time_s": index * MODEL_CARD_DT_S,
        })
    return samples


def simulate_ic_card(
    *,
    balance: int = PRINTED_BALANCE,
    fare: int = PRINTED_FARE,
    threshold_v: float = MODEL_CARD_THRESHOLD_V,
) -> dict[str, Any]:
    """Approach the gate, power the card from the changing flux, then settle the fare."""
    if isinstance(balance, bool) or not isinstance(balance, int) or balance < 0:
        raise ValueError("balance must be a nonnegative integer")
    if isinstance(fare, bool) or not isinstance(fare, int) or fare < 0:
        raise ValueError("fare must be a nonnegative integer")
    if fare > balance:
        raise ValueError("fare exceeds the balance")
    limit = validate_finite(threshold_v, "threshold_v", positive=True)
    ref = _faraday()
    samples = _card_flux_samples()
    peak_emf = 0.0
    powered_sample = None
    for previous, current in zip(samples, samples[1:]):
        dphi_dt = (current["flux_wb"] - previous["flux_wb"]) / MODEL_CARD_DT_S
        emf = float(ref.faraday_emf(MODEL_CARD_TURNS, dphi_dt))
        current["emf_v"] = emf
        peak_emf = max(peak_emf, abs(emf))
        if powered_sample is None and abs(emf) >= limit:
            powered_sample = current
    if powered_sample is None:
        raise ValueError("approach did not induce enough emf to power the card")
    remaining = balance - fare
    # The ordered power event occurs at the first threshold crossing, not the
    # last observation of the model approach. The remaining steps have no timing.
    frames = _walk(CARD_ORDER, {"powered": powered_sample["time_s"]})
    return {
        "states": [frame["state"] for frame in frames],
        "frames": frames,
        "samples": numbered_observations(samples),
        "peak_emf_v": peak_emf,
        "powered_at_m": powered_sample["distance_m"],
        "balance": balance,
        "fare": fare,
        "remaining": remaining,
        "printed_remaining_matches": remaining == PRINTED_REMAINING and balance == PRINTED_BALANCE,
        "axis": "step",
        "timeline_printed": False,
        "animation_played": False,
        "video_prints_coil_voltage": False,
    }


def simulate_situations() -> dict[str, Any]:
    """Return the three still walks."""
    return {
        "pc_boot": simulate_pc_boot(),
        "line": simulate_line_message(),
        "ic_card": simulate_ic_card(),
    }
