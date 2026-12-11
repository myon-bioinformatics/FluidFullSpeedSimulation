"""Cross-domain integer-packet flow, buffering, and conservation models.

Covers three non-hydraulic domains using the same discrete conservation law
(total_in == processed + queued + dropped):
- ``traffic``: road bottleneck (unbounded queue, zero drops)
- ``network``: finite-buffer packet queue (drops when buffer is full)
- ``supply``: factory-to-store inventory reservoir
"""

from __future__ import annotations


def simulate_domain_flow(
    domain: str,
    *,
    inflow_per_step: int = 6,
    capacity_per_step: int = 4,
    buffer_limit: int = 18,
    steps: int = 10,
) -> dict:
    """Run ``steps`` discrete inflow/buffer/outflow steps with exact packet conservation."""
    if domain not in ("traffic", "network", "supply"):
        raise ValueError(f"unknown domain: {domain!r}")
    for name, value in (
        ("inflow_per_step", inflow_per_step),
        ("capacity_per_step", capacity_per_step),
        ("buffer_limit", buffer_limit),
        ("steps", steps),
    ):
        if not isinstance(value, int) or isinstance(value, bool):
            raise ValueError(f"{name} must be an integer")
    if inflow_per_step < 0 or capacity_per_step < 0 or buffer_limit < 1 or steps < 1:
        raise ValueError("invalid flow or buffer parameters")

    queued = 0
    processed = 0
    dropped = 0
    total_in = 0

    for _ in range(steps):
        total_in += inflow_per_step
        available = queued + inflow_per_step
        if domain == "network" and available > buffer_limit:
            dropped += available - buffer_limit
            available = buffer_limit
        out = min(available, capacity_per_step)
        processed += out
        queued = available - out

    return {
        "domain": domain,
        "total_in": total_in,
        "processed": processed,
        "queued": queued,
        "dropped": dropped,
        "conserved": total_in == (processed + queued + dropped),
    }
