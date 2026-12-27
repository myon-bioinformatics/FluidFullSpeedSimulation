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
    record: bool = False,
) -> dict:
    """Run ``steps`` discrete inflow/buffer/outflow steps with exact packet conservation.

    ``record`` adds ``samples``: the running totals after every step, from step 0.
    """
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
    samples = [{"step": 0, "total_in": 0, "processed": 0, "queued": 0, "dropped": 0}]

    for step in range(1, steps + 1):
        total_in += inflow_per_step
        available = queued + inflow_per_step
        if domain == "network" and available > buffer_limit:
            dropped += available - buffer_limit
            available = buffer_limit
        out = min(available, capacity_per_step)
        processed += out
        queued = available - out
        samples.append({"step": step, "total_in": total_in, "processed": processed, "queued": queued,
                        "dropped": dropped})

    return {
        "domain": domain,
        "total_in": total_in,
        "processed": processed,
        "queued": queued,
        "dropped": dropped,
        "conserved": total_in == (processed + queued + dropped),
        **({"samples": samples} if record else {}),
    }
