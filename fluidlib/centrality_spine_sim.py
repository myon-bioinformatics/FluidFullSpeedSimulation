"""Discrete path acceptance for existing simulation graphs (no animation).

Money, gold, rare-metal and circulation graphs are read from the existing
circuit builders. The bridge model stays as the earlier case. Recorded
spines and paths are the ONTO results for those graphs. This module
checks that each path step is a circuit edge. It does not recompute
centrality.
"""

from __future__ import annotations

import ffss


BRIDGE_EDGES = (
    ("a", "b"), ("b", "c"), ("c", "a"),
    ("c", "d"), ("d", "e"),
    ("e", "f"), ("f", "g"), ("g", "e"),
    ("h", "a"), ("h", "i"), ("h", "j"),
)


def _hub(kind: str) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    spec = ffss.hub_spec(kind)
    nodes = tuple(tank["name"] for tank in spec["tanks"])
    edges = tuple((link["src"], link["dst"]) for link in spec["links"])
    return nodes, edges


def _circulation() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    network = ffss.circulation_network()
    return tuple(network.nodes), tuple((link["src"], link["dst"]) for link in network.links)


def cases() -> list[dict]:
    money_nodes, money_edges = _hub("money")
    gold_nodes, gold_edges = _hub("gold")
    metal_nodes, metal_edges = _hub("rare-metal")
    blood_nodes, blood_edges = _circulation()
    return [
        {
            "name": "bridge",
            "edges": BRIDGE_EDGES,
            "spine": ("c", "a", "d"),
            "path": ("a", "c", "d"),
        },
        {
            "name": "ffss-money",
            "nodes": money_nodes,
            "edges": money_edges,
            "spine": ("town", "central-bank", "bank-a", "bank-b", "bank-c"),
            "path": ("bank-a", "central-bank", "bank-b"),
        },
        {
            "name": "ffss-gold",
            "nodes": gold_nodes,
            "edges": gold_edges,
            "spine": ("town", "vault", "bank-a", "bank-b", "bank-c"),
            "path": ("bank-a", "vault", "bank-b"),
        },
        {
            "name": "ffss-rare-metal",
            "nodes": metal_nodes,
            "edges": metal_edges,
            "spine": ("market", "mine", "maker-a"),
            "path": ("market", "maker-a", "refiner-a", "mine"),
        },
        {
            "name": "ffss-circulation",
            "nodes": blood_nodes,
            "edges": blood_edges,
            "spine": ("artery", "vein", "heart", "lung"),
            "path": ("artery", "brain", "vein"),
        },
    ]


def simulate_centrality_spine() -> dict:
    rows = []
    for case in cases():
        edges = {frozenset(edge) for edge in case["edges"]}
        path = case["path"]
        path_ok = all(frozenset(pair) in edges for pair in zip(path, path[1:]))
        rows.append({
            "name": case["name"],
            "edges": len(case["edges"]),
            "spine": list(case["spine"]),
            "path": list(path),
            "path_length": len(path) - 1,
            "path_ok": path_ok,
        })
    return {
        "schema": "centrality-spine/v1",
        "graphs": len(rows),
        "cases": rows,
        "path_ok": all(row["path_ok"] for row in rows),
        "animation_played": False,
        "accepted": len(rows) == 5 and all(row["path_ok"] for row in rows),
    }
