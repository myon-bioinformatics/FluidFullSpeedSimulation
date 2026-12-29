"""🌊 fluidlib — FluidFullSpeedSimulation の内部モジュール群（fixedq・fluids・moniac_engine・pixelwater）。"""

from functools import cache

__all__ = ["fixedq", "fluids", "moniac_engine", "pixelwater"]


def bisection(below, lo: float, hi: float, steps: int = 200) -> float:
    """単調な条件の境目を二分法で探す。``below(x)`` が真なら境目は x より上（lo を x へ）。``steps`` 回後の中点。"""
    for _ in range(steps):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if below(mid) else (lo, mid)
    return 0.5 * (lo + hi)


def load_cli_args():
    """vendor/cli_args.py as "fluidfullspeedsimulation_cli_args", loaded and source-checked by its own load_vendored."""
    import runpy, sys
    from pathlib import Path

    source = Path(__file__).resolve().parents[1] / "vendor/cli_args.py"
    load = getattr(sys.modules.get("fluidfullspeedsimulation_cli_args"), "load_vendored", None) or runpy.run_path(str(source))["load_vendored"]
    return load("fluidfullspeedsimulation_cli_args", source)

@cache
def guide_tables():
    """📜 fluidlib/guide_tables.toon (hand-edited tables: guides, lesson steps, demos, gait presets), read once with
    Ironmate's parse_toon (vendor/json_structure.py); each module keeps its own branch of the one tree."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    reader = load_cli_args().load_vendored("fluidfullspeedsimulation_json_structure", root / "vendor/json_structure.py")
    return reader.parse_toon((root / "fluidlib/guide_tables.toon").read_bytes())

def load_thermal_reference():
    """Load the exact SSIS scientific reference via the existing path loader."""
    from pathlib import Path

    return load_cli_args().load_vendored(
        "fluidfullspeedsimulation_thermal_reference",
        Path(__file__).resolve().parents[1] / "vendor/ssis_thermal_reference.py",
    )
