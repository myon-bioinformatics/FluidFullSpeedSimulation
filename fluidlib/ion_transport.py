"""Exact integer-packet operations for declared reaction and ion transport.

Species keys may include compartments. A packet has the same amount of
substance for every species. No rate law, chemistry inference, voltage
model or transport scheduler is supplied here. SSIS owns analytic chemistry
and the independent element/charge-balance check of reaction declarations.
"""


def _count(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def reaction_step(inventory, stoichiometry, max_extent):
    """Apply a bounded forward reaction in place and return its integer extent.

    Negative coefficients consume, positive coefficients produce. Every
    participating key must be present even if its inventory is zero.
    Validate all participants before changing any inventory. The caller owns
    chemical balance and the requested step limit; no kinetics are inferred.
    """
    limit = _count(max_extent, "max_extent")
    if not isinstance(inventory, dict) or not isinstance(stoichiometry, dict) or not stoichiometry:
        raise ValueError("expected inventory and nonempty stoichiometry mappings")
    if any(type(name) is not str or not name.strip() or type(nu) is not int or nu == 0
           for name, nu in stoichiometry.items()):
        raise ValueError("stoichiometry requires named nonzero integer coefficients")
    if not min(stoichiometry.values()) < 0 < max(stoichiometry.values()):
        raise ValueError("reaction requires both reactants and products")
    before = {}
    for name in stoichiometry:
        if name not in inventory:
            raise ValueError(f"missing inventory: {name}")
        before[name] = _count(inventory[name], name)
    extent = min(limit, *(before[name] // -nu for name, nu in stoichiometry.items() if nu < 0))
    for name, nu in stoichiometry.items():
        inventory[name] = before[name] + nu * extent
    return extent


def transfer_packets(inventory, source, destination, max_packets):
    """Move the same species between two distinct inventories; no packet loss."""
    if source == destination:
        raise ValueError("source and destination must differ")
    return reaction_step(inventory, {source: -1, destination: 1}, max_packets)


def packet_charge(inventory, charge_numbers):
    """Return signed charge in elementary-charge packet units, exactly.

    The supplied species select the compartment or other subset being
    measured. Neutral species may be omitted; charge numbers are integers.
    """
    if not isinstance(inventory, dict) or not isinstance(charge_numbers, dict) or not charge_numbers:
        raise ValueError("expected inventory and nonempty charge-number mappings")
    total = 0
    for name, z in charge_numbers.items():
        if type(name) is not str or not name.strip() or type(z) is not int or name not in inventory:
            raise ValueError(f"invalid charge species: {name}")
        total += _count(inventory[name], name) * z
    return total
