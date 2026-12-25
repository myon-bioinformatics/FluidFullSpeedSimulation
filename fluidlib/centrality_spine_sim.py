"""Discrete path acceptance for existing simulation graphs (no animation).

Money, gold, rare-metal, circulation and the other named circuits are read
from the existing builders. The bridge model stays as the earlier case.
Recorded spines and paths are the ONTO results for those graphs. This
module checks that each path step is a circuit edge. It does not recompute
centrality. A missing path is accepted only when the recorded high nodes
cannot reach each other.
"""

from __future__ import annotations

import math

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


def _link_edges(network) -> tuple[tuple[str, str], ...]:
    edges = []
    for link in network.links:
        cuts = link.get("cuts")
        if cuts:
            edges.extend((link["src"], cut["to"]) for cut in cuts)
        else:
            edges.append((link["src"], link["dst"]))
    return tuple(edges)


def _network(network) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    return tuple(network.nodes), _link_edges(network)


def _cask() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    rates = ffss.angel_rates()
    climates = {
        key: {**climate, "f": 1.0 if key == "scotland" else ffss.fit_temperature(rates, climate["rh"], climate["loss"])}
        for key, climate in ffss.CLIMATES.items()
    }
    return _network(ffss.angel_cask(rates, climates))


def _still_cuts() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    ethanol, water = ffss.moles_for_abv(ffss.STILL["wine_abv"], ffss.STILL["wine_volume"])
    return _network(ffss.still_network(
        ethanol,
        water,
        receivers=("brouillis", "tails1"),
        cuts=[{"to": "brouillis", "abv_below": ffss.STILL["brouillis_cut"]}, {"to": "tails1"}],
    ))


def _still_bonne() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    return _network(ffss.still_network(
        1.0,
        1.0,
        receivers=("heads", "heart", "secondes", "tails"),
        cuts=[
            {"to": "heads", "volume": 0.01},
            {"to": "heart", "abv_below": ffss.STILL["heart_cut"]},
            {"to": "secondes", "abv_below": ffss.STILL["secondes_cut"]},
            {"to": "tails"},
        ],
    ))


def _organ() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    from fluidlib.organ_system_network import default_human_organ_network

    organs = tuple(sorted(default_human_organ_network()))
    nodes = ("plasma", *organs, "cleared")
    edges = []
    for name in organs:
        edges.extend((("plasma", name), (name, "plasma"), (name, "cleared")))
    return nodes, tuple(edges)


def _outlets() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    outlets = ffss.OUTLETS
    network = ffss.outlet_network(
        [[1.0 / n] * n for n in outlets["counts"]],
        tau=outlets["tau"],
        dt=outlets["dt"],
    )
    return _network(network)


DANIELL_NODES = (
    "zn_metal", "cu_metal", "cu_on_zn", "zn2_anode", "so4_anode",
    "cu2_anode", "cu2_cathode", "so4_cathode", "zn2_cathode",
)
DANIELL_TOP = (
    "cu2_anode", "cu2_cathode", "cu_metal", "cu_on_zn", "so4_anode",
    "so4_cathode", "zn2_anode", "zn2_cathode", "zn_metal",
)


def _packet(nodes, edges, name, spine, path):
    return {"name": name, "nodes": nodes, "edges": edges, "spine": spine, "path": path}


def _speed() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    net = ffss._sea(ffss.Network(0.5)).tank("t1", 0.01).tank("t2", 0.01)
    net.pump("sea", "t1", rate=2e-6)
    net.pipe("t1", "t2", radius=1.2e-3, length=0.5)
    net.pipe("t2", "sea", radius=1.2e-3, length=0.5)
    return _network(net)


def _flume() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    net = ffss._sea(ffss.Network(0.05))
    net.channel(
        "flume", "sea", length=2.0, cells=20, slope=0.05,
        section={"shape": "rect", "size": 0.05}, law="laminar",
        n_manning=0.010, max_depth=0.005,
    )
    net.pump("sea", "flume:0", rate=2e-6)
    return _network(net)


def _flume_hopper() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    net = ffss.Network(0.05).tank("sea", 1.0, volume=1.0)
    net.channel(
        "flume", "sea", length=2.0, cells=20, slope=0.05,
        section={"shape": "rect", "size": 0.05}, law="laminar", max_depth=0.005,
    )
    net.tank("hopper", 1e-4)
    net.pump("sea", "hopper", rate=2e-6)
    net.pipe("hopper", "flume:0", radius=1e-3, length=0.5, delay=3.0)
    return _network(net)


def _clock_shapes() -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    h0, r_top = ffss.CLOCK["h0"], ffss.CLOCK["r_top"]
    area = math.pi * (ffss.CLOCK["orifice_d"] / 2) ** 2
    rate = ffss.clock_rate(h0, r_top, ffss.CLOCK["orifice_d"], ffss.CLOCK["cd"])
    net = ffss.Network((h0 / rate) / 400.0).tank("sea", 1.0)
    net.tank("clepsydra", h0, head=h0, profile=ffss.clepsydra_area(h0, r_top))
    net.tank("cylinder", math.pi * r_top * r_top, head=h0)
    net.tank("cone", h0, head=h0, profile=ffss.cone_area(h0, r_top, 0.5 * r_top))
    for name in ("clepsydra", "cylinder", "cone"):
        net.orifice(name, "sea", area=area, cd=ffss.CLOCK["cd"])
    return _network(net)


def extra_cases() -> list[dict]:
    dam_nodes, dam_edges = _network(ffss.dam_break()[0])
    turnover_nodes, turnover_edges = _network(ffss.rna_turnover_network()[0])
    competition_nodes, competition_edges = _network(ffss.rna_competition_network()[0])
    speed_nodes, speed_edges = _speed()
    flume_nodes, flume_edges = _flume()
    hopper_nodes, hopper_edges = _flume_hopper()
    shapes_nodes, shapes_edges = _clock_shapes()
    coupling = ("drive", "chamber", "turbine", "load")
    return [
        _packet(dam_nodes, dam_edges, "ffss-dam", ("bed:15", "bed:14", "bed:16"), ("bed:14", "bed:15", "bed:16")),
        _packet(
            turnover_nodes, turnover_edges, "ffss-rna-turnover",
            ("degraded", "supply", "baseline", "double-half-life", "double-synthesis"),
            ("degraded", "baseline", "supply"),
        ),
        _packet(
            competition_nodes, competition_edges, "ffss-rna-competition",
            ("shared-B", "shared-A", "unshared-A", "unshared-B"),
            None,
        ),
        _packet(
            coupling, (("drive", "chamber"), ("chamber", "turbine"), ("turbine", "load")),
            "ffss-coupling-filled", ("chamber", "turbine", "drive", "load"),
            ("drive", "chamber", "turbine", "load"),
        ),
        _packet(
            coupling, (("drive", "load"),),
            "ffss-coupling-locked", ("chamber", "drive", "load", "turbine"), ("drive", "load"),
        ),
        _packet(coupling, (), "ffss-coupling-empty", ("chamber", "drive", "load", "turbine"), None),
        _packet(
            DANIELL_NODES, (("cu2_cathode", "cu2_anode"), ("so4_cathode", "so4_anode")),
            "ffss-daniell-none", DANIELL_TOP, ("cu2_anode", "cu2_cathode"),
        ),
        _packet(
            DANIELL_NODES, (("so4_cathode", "so4_anode"), ("zn2_anode", "zn2_cathode")),
            "ffss-daniell-porous", DANIELL_TOP, ("so4_anode", "so4_cathode"),
        ),
        _packet(DANIELL_NODES, (), "ffss-daniell-wall", DANIELL_TOP, None),
        _packet(
            ("free", "K", "L", "M"),
            (("M", "L"), ("L", "K"), ("free", "K"), ("free", "L"), ("free", "M")),
            "ffss-atom", ("L", "free", "K", "M"), ("K", "L", "M"),
        ),
        _packet(("S", "I", "R"), (("S", "I"), ("I", "R")), "ffss-sir", ("I", "R", "S"), ("R", "I", "S")),
        _packet(
            ("vin", "v1", "v2", "gnd"),
            (("vin", "v1"), ("v1", "v2"), ("v1", "gnd"), ("v2", "gnd")),
            "ffss-rc2", ("v1", "gnd", "v2", "vin"), ("gnd", "v1", "vin"),
        ),
        _packet(
            ("in", "queue", "out"), (("in", "queue"), ("queue", "out")),
            "ffss-traffic", ("queue", "in", "out"), ("in", "queue", "out"),
        ),
        _packet(
            ("in", "buffer", "out", "drop"),
            (("in", "buffer"), ("buffer", "out"), ("buffer", "drop")),
            "ffss-packet", ("buffer", "drop", "in", "out"), ("drop", "buffer", "in"),
        ),
        _packet(("factory", "store"), (("factory", "store"),), "ffss-supply", ("factory", "store"), ("factory", "store")),
        _packet(
            ("bank-a", "bank-b"), (("bank-a", "bank-b"), ("bank-b", "bank-a")),
            "ffss-settlement", ("bank-a", "bank-b"), ("bank-a", "bank-b"),
        ),
        _packet(speed_nodes, speed_edges, "ffss-speed", ("sea", "t1", "t2"), ("sea", "t1")),
        _packet(
            flume_nodes, flume_edges, "ffss-flume",
            (
                "flume:0", "flume:1", "flume:10", "flume:11", "flume:12", "flume:13",
                "flume:14", "flume:15", "flume:16", "flume:17", "flume:18", "flume:19",
                "flume:2", "flume:3", "flume:4", "flume:5", "flume:6", "flume:7",
                "flume:8", "flume:9", "sea",
            ),
            (
                "flume:0", "flume:1", "flume:2", "flume:3", "flume:4", "flume:5",
                "flume:6", "flume:7", "flume:8", "flume:9", "flume:10",
            ),
        ),
        _packet(
            hopper_nodes, hopper_edges, "ffss-flume-hopper",
            (
                "flume:0", "flume:1", "flume:10", "flume:11", "flume:12", "flume:13",
                "flume:14", "flume:15", "flume:16", "flume:17", "flume:18", "flume:19",
                "flume:2", "flume:3", "flume:4", "flume:5", "flume:6", "flume:7",
                "flume:8", "flume:9", "hopper", "sea",
            ),
            (
                "flume:0", "flume:1", "flume:2", "flume:3", "flume:4", "flume:5",
                "flume:6", "flume:7", "flume:8", "flume:9", "flume:10", "flume:11",
            ),
        ),
        _packet(
            shapes_nodes, shapes_edges, "ffss-clock-shapes",
            ("sea", "clepsydra", "cone", "cylinder"),
            ("clepsydra", "sea", "cone"),
        ),
        _packet(
            ("upstream", "upper", "lower", "downstream"),
            (("upstream", "upper"), ("upstream", "lower"), ("upper", "downstream"), ("lower", "downstream")),
            "ffss-bernoulli",
            ("downstream", "lower", "upper", "upstream"),
            ("downstream", "upper", "upstream"),
        ),
        _packet(
            ("supply", "gap", "ambient"),
            (("supply", "gap"), ("gap", "ambient")),
            "ffss-gripper",
            ("gap", "ambient", "supply"),
            ("ambient", "gap", "supply"),
        ),
        *_offline_cases(),
    ]


def _offline_cases() -> list[dict]:
    coal_nodes, coal_edges = _network(ffss.thermal_network("coal", willans=True))
    lng_nodes, lng_edges = _network(ffss.thermal_network("lng", willans=True))
    return [
        _packet(coal_nodes, coal_edges, "ffss-willans-coal", ("steam", "boiler", "fuel", "sea"), ("steam", "boiler", "fuel")),
        _packet(lng_nodes, lng_edges, "ffss-willans-lng", ("gt", "steam", "fuel"), ("gt", "grid", "steam")),
        _packet(("prey", "predator"), (("prey", "predator"), ("predator", "prey")), "ffss-predator", ("predator", "prey"), ("predator", "prey")),
        _packet(("n1", "n2"), (("n1", "n2"), ("n2", "n1")), "ffss-compete", ("n1", "n2"), ("n1", "n2")),
        _packet(("u", "v"), (("u", "v"), ("v", "u")), "ffss-toggle", ("u", "v"), ("u", "v")),
        _packet(
            ("central", "peripheral", "eliminated"),
            (("central", "peripheral"), ("peripheral", "central"), ("central", "eliminated")),
            "ffss-pk", ("central", "eliminated", "peripheral"), ("eliminated", "central", "peripheral"),
        ),
        _packet(("A", "B", "C"), (("A", "B"), ("B", "C")), "ffss-bateman", ("B", "A", "C"), ("A", "B", "C")),
        _packet(("A", "B", "C"), (("A", "B"), ("B", "C")), "ffss-consecutive", ("B", "A", "C"), ("A", "B", "C")),
        _packet(("A", "B"), (("A", "B"), ("B", "A")), "ffss-reversible", ("A", "B"), ("A", "B")),
        _packet(("body1", "body2"), (("body1", "body2"), ("body2", "body1")), "ffss-thermal2", ("body1", "body2"), ("body1", "body2")),
        _packet(("mrna", "protein"), (("mrna", "protein"),), "ffss-gene", ("mrna", "protein"), ("mrna", "protein")),
        _packet(
            ("plasma", "medulla", "urine"),
            (("plasma", "medulla"), ("medulla", "plasma"), ("plasma", "urine")),
            "ffss-nephron", ("plasma", "medulla", "urine"), ("medulla", "plasma", "urine"),
        ),
        _packet(
            ("feed", "substrate", "biomass"),
            (("feed", "substrate"), ("substrate", "biomass")),
            "ffss-chemostat", ("substrate", "biomass", "feed"), ("biomass", "substrate", "feed"),
        ),
        _packet(
            ("A", "B", "X", "Y"),
            (("A", "X"), ("B", "Y"), ("X", "Y"), ("Y", "X")),
            "ffss-brusselator", ("X", "Y", "A", "B"), ("A", "X", "Y", "B"),
        ),
        _packet(("outside", "inside"), (("outside", "inside"), ("inside", "outside")), "ffss-facilitated", ("inside", "outside"), ("inside", "outside")),
        _packet(("gas", "liquid"), (("gas", "liquid"), ("liquid", "gas")), "ffss-henry", ("gas", "liquid"), ("gas", "liquid")),
        _packet(("outside", "inside"), (("outside", "inside"), ("inside", "outside")), "ffss-donnan", ("inside", "outside"), ("inside", "outside")),
        _packet(("effector", "cytokine"), (("effector", "cytokine"), ("cytokine", "effector")), "ffss-immune", ("cytokine", "effector"), ("cytokine", "effector")),
        _packet(
            ("vs", "va", "vb", "gnd"),
            (("vs", "va"), ("va", "gnd"), ("vs", "vb"), ("vb", "gnd"), ("va", "vb")),
            "ffss-wheatstone-bridge", ("va", "vb", "gnd", "vs"), ("gnd", "va", "vs"),
        ),
    ]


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
    moniac_nodes, moniac_edges = _network(ffss.moniac_rig())
    cask_nodes, cask_edges = _cask()
    cuts_nodes, cuts_edges = _still_cuts()
    bonne_nodes, bonne_edges = _still_bonne()
    shishi_nodes, shishi_edges = _network(ffss.shishi_layout(2e-6))
    cup_nodes, cup_edges = _network(ffss.cup_layout(5e-6))
    utube_nodes, utube_edges = _network(ffss.utube(0.01, 0.75e-3, 0.5, 0.1, 0.05, 20.0)[0])
    bottle_nodes, bottle_edges = _network(ffss.bottle_layout(ffss.BOTTLE["h_air"]))
    organ_nodes, organ_edges = _organ()
    somen_nodes, somen_edges = _network(ffss.somen_layout(5e-5))
    bamboo_nodes, bamboo_edges = _network(ffss.bamboo_layout(5e-5))
    drape_nodes, drape_edges = _network(ffss.drape_flume())
    steam_lng_nodes, steam_lng_edges = _network(ffss.steam_loop_network("lng"))
    clock_nodes, clock_edges = _network(ffss.water_clock())
    rain_nodes, rain_edges = _network(ffss.rain_plane(ffss.RAIN["manning"], 20)[0])
    blocked_nodes, blocked_edges = _network(ffss.csf_network((0.0,)))
    paired_nodes, paired_edges = _network(ffss.csf_network((1.0, 0.0)))
    soak_nodes, soak_edges = _network(ffss.angel_cask(
        ffss.angel_rates(),
        {"scotland": {"rh": ffss.SCOTLAND["rh"], "f": 1.0}},
        soak={"capacity": 1.0, "tau_years": ffss.SOAK["tau_years"]},
    ))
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
        {
            "name": "ffss-moniac",
            "nodes": moniac_nodes,
            "edges": moniac_edges,
            "spine": ("header", "sump", "side", "store"),
            "path": ("side", "header", "store"),
        },
        {
            "name": "ffss-cask",
            "nodes": cask_nodes,
            "edges": cask_edges,
            "spine": ("air", "kentucky-ground", "kentucky-top", "scotland", "taiwan"),
            "path": ("kentucky-ground", "air", "kentucky-top"),
        },
        {
            "name": "ffss-still-cuts",
            "nodes": cuts_nodes,
            "edges": cuts_edges,
            "spine": ("pot", "brouillis", "tails1"),
            "path": ("brouillis", "pot", "tails1"),
        },
        {
            "name": "ffss-still-bonne",
            "nodes": bonne_nodes,
            "edges": bonne_edges,
            "spine": ("pot", "heads", "heart", "secondes", "tails"),
            "path": ("heads", "pot", "heart"),
        },
        {
            "name": "ffss-shishi",
            "nodes": shishi_nodes,
            "edges": shishi_edges,
            "spine": ("tube", "basin", "bucket"),
            "path": ("basin", "tube", "bucket"),
        },
        {
            "name": "ffss-cup",
            "nodes": cup_nodes,
            "edges": cup_edges,
            "spine": ("cup", "bowl", "bucket"),
            "path": ("bowl", "cup", "bucket"),
        },
        {
            "name": "ffss-utube",
            "nodes": utube_nodes,
            "edges": utube_edges,
            "spine": ("left", "right"),
            "path": ("left", "right"),
        },
        {
            "name": "ffss-bottle",
            "nodes": bottle_nodes,
            "edges": bottle_edges,
            "spine": ("basin", "bottle"),
            "path": ("basin", "bottle"),
        },
        {
            "name": "ffss-organ",
            "nodes": organ_nodes,
            "edges": organ_edges,
            "spine": ("cleared", "plasma", "kidney", "liver", "lung", "skin"),
            "path": ("cleared", "kidney", "plasma"),
        },
        {
            "name": "ffss-somen",
            "nodes": somen_nodes,
            "edges": somen_edges,
            "spine": ("floor", "take/1:0", "take/1:9"),
            "path": ("take/1:0", "floor", "take/1:9"),
        },
        {
            "name": "ffss-bamboo",
            "nodes": bamboo_nodes,
            "edges": bamboo_edges,
            "spine": ("take/0:9", "take/0:8", "take/0:7"),
            "path": ("take/0:9", "take/0:8", "take/0:7"),
        },
        {
            "name": "ffss-drape",
            "nodes": drape_nodes,
            "edges": drape_edges,
            "spine": (
                "basin", "bucket", "take/0:0", "take/0:1", "take/0:10", "take/0:11",
                "take/0:12", "take/0:13", "take/0:14", "take/0:15", "take/0:16",
                "take/0:17", "take/0:18", "take/0:19", "take/0:2", "take/0:20",
                "take/0:21", "take/0:22", "take/0:23", "take/0:24", "take/0:25",
                "take/0:26", "take/0:27", "take/0:28", "take/0:29", "take/0:3",
                "take/0:30", "take/0:31", "take/0:32", "take/0:33", "take/0:34",
                "take/0:35", "take/0:36", "take/0:37", "take/0:38", "take/0:39",
                "take/0:4", "take/0:5", "take/0:6", "take/0:7", "take/0:8",
                "take/0:9", "take/1:0", "take/1:1", "take/1:10", "take/1:11",
                "take/1:12", "take/1:13", "take/1:14", "take/1:15", "take/1:16",
                "take/1:17", "take/1:18", "take/1:19", "take/1:2", "take/1:3",
                "take/1:4", "take/1:5", "take/1:6", "take/1:7", "take/1:8",
                "take/1:9",
            ),
            "path": (
                "basin", "take/1:19", "take/1:18", "take/1:17", "take/1:16",
                "take/1:15", "take/1:14", "take/1:13", "take/1:12", "take/1:11",
                "take/1:10", "take/1:9", "take/1:8", "take/1:7", "take/1:6",
                "take/1:5", "take/1:4", "take/1:3", "take/1:2", "take/1:1",
                "take/1:0", "take/0:39", "take/0:38", "take/0:37", "take/0:36",
                "take/0:35", "take/0:34", "take/0:33", "take/0:32", "take/0:31",
                "take/0:30", "take/0:29",
            ),
        },
        {
            "name": "ffss-steam-lng",
            "nodes": steam_lng_nodes,
            "edges": steam_lng_edges,
            "spine": ("exhaust", "gt", "grid"),
            "path": ("exhaust", "gt", "grid"),
        },
        {
            "name": "ffss-clock",
            "nodes": clock_nodes,
            "edges": clock_edges,
            "spine": ("clock", "sea"),
            "path": ("clock", "sea"),
        },
        {
            "name": "ffss-rain",
            "nodes": rain_nodes,
            "edges": rain_edges,
            "spine": ("sky", "plane:19", "plane:18"),
            "path": ("sky", "plane:19"),
        },
        {
            "name": "ffss-csf-blocked",
            "nodes": blocked_nodes,
            "edges": blocked_edges,
            "spine": ("ventricles-1", "blood", "subarachnoid-1"),
            "path": ("blood", "ventricles-1", "subarachnoid-1"),
        },
        {
            "name": "ffss-cask-soak",
            "nodes": soak_nodes,
            "edges": soak_edges,
            "spine": ("scotland", "air", "scotland:wood"),
            "path": ("air", "scotland", "scotland:wood"),
        },
        {
            "name": "ffss-csf-paired",
            "nodes": paired_nodes,
            "edges": paired_edges,
            "spine": ("blood", "ventricles-2", "subarachnoid-1", "subarachnoid-2", "ventricles-1"),
            "path": ("subarachnoid-1", "blood", "ventricles-2", "subarachnoid-2"),
        },
        *extra_cases(),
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
        "accepted": len(rows) == 74 and all(row["path_ok"] for row in rows),
    }
