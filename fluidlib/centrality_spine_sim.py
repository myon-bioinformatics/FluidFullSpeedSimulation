"""Discrete model-graph path acceptance (stdlib, no animation).

The model joins two triangles with a bridge, adds a leaf hub and one
isolated node. The selected spine and the shortest path are the ONTO
results for this model. This module checks that each path step is a
model edge and that the reading line is not stored as an edge. It does
not recompute centrality.
"""

from __future__ import annotations


NODES = tuple("abcdefghijz")
EDGES = (
    ("a", "b"), ("b", "c"), ("c", "a"),
    ("c", "d"), ("d", "e"),
    ("e", "f"), ("f", "g"), ("g", "e"),
    ("h", "a"), ("h", "i"), ("h", "j"),
)
SPINE = ("c", "a", "d")
PATH = ("a", "c", "d")


def _edge_set() -> set[frozenset[str]]:
    return {frozenset(edge) for edge in EDGES}


def simulate_centrality_spine() -> dict:
    edges = _edge_set()
    path_ok = all(frozenset(pair) in edges for pair in zip(PATH, PATH[1:]))
    invented = frozenset(("a", "d")) in edges
    spine_is_edge = all(frozenset(pair) in edges for pair in zip(SPINE, SPINE[1:]))
    return {
        "schema": "centrality-spine/v1",
        "nodes": len(NODES),
        "edges": len(EDGES),
        "spine": list(SPINE),
        "path": list(PATH),
        "path_length": len(PATH) - 1,
        "path_ok": path_ok,
        "direct_edge": invented,
        "spine_steps_are_edges": spine_is_edge,
        "isolated": "z",
        "animation_played": False,
        "accepted": path_ok and not invented and not spine_is_edge,
    }
