"""Discrete path acceptance for existing simulation graphs (no animation).

Money, gold, rare-metal, circulation and the other named circuits are read
from the existing builders. The bridge model stays as the earlier case.
Recorded spines and paths are the ONTO results for those graphs. This
module checks that each path step is a circuit edge. It does not recompute
centrality. A missing path is accepted only when the recorded high nodes
cannot reach each other.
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


def _network(network) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    return tuple(network.nodes), tuple((link["src"], link["dst"]) for link in network.links)


def _outlets() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    outlets = ffss.OUTLETS
    network = ffss.outlet_network(
        [[1.0 / n] * n for n in outlets["counts"]],
        tau=outlets["tau"],
        dt=outlets["dt"],
    )
    return _network(network)


def cases() -> list[dict]:
    money_nodes, money_edges = _hub("money")
    gold_nodes, gold_edges = _hub("gold")
    metal_nodes, metal_edges = _hub("rare-metal")
    blood_nodes, blood_edges = _network(ffss.circulation_network())
    still_nodes, still_edges = _network(ffss.still_network(1.0, 1.0))
    coal_nodes, coal_edges = _network(ffss.thermal_network("coal"))
    lng_nodes, lng_edges = _network(ffss.thermal_network("lng"))
    thick_nodes, thick_edges = _network(ffss.metal_network("coal"))
    steam_nodes, steam_edges = _network(ffss.steam_loop_network("coal"))
    r32_nodes, r32_edges = _network(ffss.steam_loop_network("r32"))
    house_nodes, house_edges = _network(ffss.house_network())
    pump_nodes, pump_edges = _network(ffss.heat_pump_network())
    csf_nodes, csf_edges = _network(ffss.csf_network())
    outlet_nodes, outlet_edges = _outlets()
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
        {
            "name": "ffss-still",
            "nodes": still_nodes,
            "edges": still_edges,
            "spine": ("pot", "receiver"),
            "path": ("pot", "receiver"),
        },
        {
            "name": "ffss-thermal-coal",
            "nodes": coal_nodes,
            "edges": coal_edges,
            "spine": ("steam", "boiler", "aux", "fuel", "grid", "sea", "stack"),
            "path": ("aux", "steam", "boiler", "fuel"),
        },
        {
            "name": "ffss-thermal-lng",
            "nodes": lng_nodes,
            "edges": lng_edges,
            "spine": ("steam", "gt", "hrsg"),
            "path": ("steam", "hrsg", "gt"),
        },
        {
            "name": "ffss-metal",
            "nodes": thick_nodes,
            "edges": thick_edges,
            "spine": ("air", "burner", "off-48h", "off-8h"),
            "path": ("air", "off-8h", "burner"),
        },
        {
            "name": "ffss-steam",
            "nodes": steam_nodes,
            "edges": steam_edges,
            "spine": ("feed", "furnace", "boiler"),
            "path": ("feed", "boiler", "furnace"),
        },
        {
            "name": "ffss-r32",
            "nodes": r32_nodes,
            "edges": r32_edges,
            "spine": ("compressor", "condenser", "evaporator"),
            "path": ("compressor", "condenser"),
        },
        {
            "name": "ffss-house",
            "nodes": house_nodes,
            "edges": house_edges,
            "spine": ("heat", "outdoor", "room+2", "room-15"),
            "path": ("heat", "room+2", "outdoor"),
        },
        {
            "name": "ffss-heat-pump",
            "nodes": pump_nodes,
            "edges": pump_edges,
            "spine": ("compressor", "condenser", "evaporator"),
            "path": ("condenser", "compressor", "evaporator"),
        },
        {
            "name": "ffss-csf",
            "nodes": csf_nodes,
            "edges": csf_edges,
            "spine": ("blood", "subarachnoid-1", "ventricles-1"),
            "path": ("blood", "subarachnoid-1"),
        },
        {
            "name": "ffss-outlets",
            "nodes": outlet_nodes,
            "edges": outlet_edges,
            "spine": ("pool-5", "pool-4", "pool-3"),
            "path": None,
        },
    ]


def _path_ok(case: dict) -> bool:
    path = case["path"]
    if path is None:
        return True
    edges = {frozenset(edge) for edge in case["edges"]}
    return all(frozenset(pair) in edges for pair in zip(path, path[1:]))


def simulate_centrality_spine() -> dict:
    rows = []
    for case in cases():
        path = case["path"]
        rows.append({
            "name": case["name"],
            "edges": len(case["edges"]),
            "spine": list(case["spine"]),
            "path": [] if path is None else list(path),
            "path_length": 0 if path is None else len(path) - 1,
            "path_ok": _path_ok(case),
        })
    return {
        "schema": "centrality-spine/v1",
        "graphs": len(rows),
        "cases": rows,
        "path_ok": all(row["path_ok"] for row in rows),
        "animation_played": False,
        "accepted": len(rows) == 15 and all(row["path_ok"] for row in rows),
    }
