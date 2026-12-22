"""Discrete switching acceptance for the Cockcroft-Walton ladder (no animation)."""

from __future__ import annotations

from typing import Any

from .ssis_fresnel_afir_bind import load_cockcroft_walton_reference


def _voltages(stages: int, charges: list[float], p0: float) -> list[float]:
    voltage = [0.0] * (2 * stages + 1)
    voltage[0] = p0
    level = 0.0
    for node in range(1, 2 * stages, 2):
        level += charges[node]
        voltage[node] = level
    level = p0
    for node in range(2, 2 * stages + 1, 2):
        level += charges[node]
        voltage[node] = level
    return voltage


def _plate(stages: int, charges: list[float], node: int) -> float:
    charge = charges[node] if 1 <= node <= 2 * stages else 0.0
    if node + 2 <= 2 * stages:
        charge -= charges[node + 2]
    return charge


def _settle(stages: int, charges: list[float], p0: float) -> tuple[list[float], list[float]]:
    held = charges[:]
    voltage = _voltages(stages, held, p0)
    previous = None
    for _ in range(6 * stages + 10):
        conducting = [False] + [voltage[node - 1] >= voltage[node] - 1e-12 for node in range(1, 2 * stages + 1)]
        parent = list(range(2 * stages + 1))

        def find(node: int) -> int:
            while parent[node] != node:
                parent[node] = parent[parent[node]]
                node = parent[node]
            return node

        def union(left: int, right: int) -> None:
            root_left, root_right = find(left), find(right)
            if root_left != root_right:
                parent[root_right] = root_left

        for node in range(1, 2 * stages + 1):
            if conducting[node]:
                union(node - 1, node)
        groups: dict[int, list[int]] = {}
        for node in range(2 * stages + 1):
            groups.setdefault(find(node), []).append(node)
        source = find(0)
        roots = [root for root in groups if root != source]
        index = {root: offset for offset, root in enumerate(roots)}
        size = len(roots)
        matrix = [[0.0] * size for _ in range(size)]
        rhs = [0.0] * size
        for root in roots:
            row = index[root]
            rhs[row] = sum(_plate(stages, held, node) for node in groups[root])
            for node in groups[root]:
                if 1 <= node <= 2 * stages:
                    matrix[row][row] += 1.0
                    if node != 1:
                        lower = node - 2
                        if find(lower) == source:
                            rhs[row] += p0
                        else:
                            matrix[row][index[find(lower)]] -= 1.0
                upper = node + 2
                if upper <= 2 * stages:
                    matrix[row][row] += 1.0
                    if find(upper) == source:
                        rhs[row] += p0
                    else:
                        matrix[row][index[find(upper)]] -= 1.0
        for column in range(size):
            pivot = max(range(column, size), key=lambda row: abs(matrix[row][column]))
            matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
            rhs[column], rhs[pivot] = rhs[pivot], rhs[column]
            for row in range(column + 1, size):
                factor = matrix[row][column] / matrix[column][column]
                for offset in range(column, size):
                    matrix[row][offset] -= factor * matrix[column][offset]
                rhs[row] -= factor * rhs[column]
        solution = [0.0] * size
        for column in range(size - 1, -1, -1):
            total = rhs[column] - sum(matrix[column][offset] * solution[offset] for offset in range(column + 1, size))
            solution[column] = total / matrix[column][column]
        voltage = [p0] * (2 * stages + 1)
        for root, nodes in groups.items():
            value = p0 if root == source else solution[index[root]]
            for node in nodes:
                voltage[node] = value
        charges = [0.0] * (2 * stages + 1)
        for node in range(1, 2 * stages + 1):
            lower = 0.0 if node == 1 else voltage[node - 2]
            charges[node] = voltage[node] - lower
        if conducting == previous:
            return charges, voltage
        previous = conducting
    return charges, voltage


def simulate_cockcroft_walton(stages: int = 3, cycles: int = 220) -> dict[str, Any]:
    ladder = load_cockcroft_walton_reference()
    charges = [0.0] * (2 * stages + 1)
    immediate_positive = _voltages(stages, charges, 1.0)
    charges, settled_positive = _settle(stages, charges, 1.0)
    immediate_negative = _voltages(stages, charges, -1.0)
    charges, settled_negative = _settle(stages, charges, -1.0)
    for _ in range(cycles - 1):
        charges, settled_positive = _settle(stages, charges, 1.0)
        charges, settled_negative = _settle(stages, charges, -1.0)
    charges, settled_positive = _settle(stages, charges, 1.0)
    expected_odd = ladder.ladder_potential(2 * stages - 1, stages, 1.0)
    expected_even = ladder.ladder_potential(2 * stages, stages, 1.0)
    facts = ladder.cockcroft_walton_facts()
    return {
        "immediate_positive_v1": immediate_positive[1],
        "immediate_positive_v2": immediate_positive[2],
        "first_settled_positive": settled_positive[1] if cycles == 1 else None,
        "immediate_negative_v1": immediate_negative[1],
        "immediate_negative_v2": immediate_negative[2],
        "settled_negative_v1": settled_negative[1],
        "top_odd_v": settled_positive[2 * stages - 1],
        "top_even_v": settled_positive[2 * stages],
        "expected_odd_v": expected_odd,
        "expected_even_v": expected_even,
        "odd_error_v": abs(settled_positive[2 * stages - 1] - expected_odd),
        "even_error_v": abs(settled_positive[2 * stages] - expected_even),
        "printed_source_v": facts["printed_source_v"],
        "preview_diode_ends_v": facts["preview_diode_ends_v"],
        "frame_printed_two_volt": facts["frame_printed_two_volt"],
        "animation_played": False,
    }


def first_cycle_part1() -> dict[str, float]:
    charges = [0.0, 0.0, 0.0]
    immediate_positive = _voltages(1, charges, 1.0)
    charges, settled_positive = _settle(1, charges, 1.0)
    immediate_negative = _voltages(1, charges, -1.0)
    charges, settled_negative = _settle(1, charges, -1.0)
    return {
        "immediate_positive_v1": immediate_positive[1],
        "immediate_positive_v2": immediate_positive[2],
        "settled_positive_v1": settled_positive[1],
        "settled_positive_v2": settled_positive[2],
        "immediate_negative_v1": immediate_negative[1],
        "immediate_negative_v2": immediate_negative[2],
        "settled_negative_v1": settled_negative[1],
        "settled_negative_v2": settled_negative[2],
    }
