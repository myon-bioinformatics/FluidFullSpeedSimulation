"""🌊 fluidlib — FluidFullSpeedSimulation の内部モジュール群（fixedq・fluids・moniac_engine・pixelwater）。"""

from functools import cache

__all__ = ["fixedq", "fluids", "moniac_engine", "pixelwater"]

# Exact SI definitions (2019 SI): the Avogadro constant is 6.02214076e23 mol⁻¹,
# Boltzmann's constant 1.380649e-23 J/K and the elementary charge 1.602176634e-19 C.
# Keep integer numerators so R = N_A*k_B and F = N_A*e are rounded only once
# to binary64; no floating-point product or ambient Decimal context is needed.
_N_A_EXACT = 602214076 * 10**15
_K_B_NUMERATOR = 1380649
_E_CHARGE_NUMERATOR = 1602176634
N_A = float(_N_A_EXACT)
K_B = _K_B_NUMERATOR / 10**29
E_CHARGE = _E_CHARGE_NUMERATOR / 10**28
H_PLANCK = 6.62607015e-34  # J s
C_LIGHT = 299792458.0  # m/s
R_GAS = (_N_A_EXACT * _K_B_NUMERATOR) / 10**29  # J/(mol K)
FARADAY = (_N_A_EXACT * _E_CHARGE_NUMERATOR) / 10**28  # C/mol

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
