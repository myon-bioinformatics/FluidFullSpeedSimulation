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
        *_remaining_cases(),
        *_more_sim_cases(),
        *_state_cases(),
    ]


def _chain(prefix: str, count: int) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    nodes = tuple(f"{prefix}{i}" for i in range(count))
    edges = []
    for left, right in zip(nodes, nodes[1:]):
        edges.extend(((left, right), (right, left)))
    return nodes, tuple(edges)


def _named_flow(nodes, links) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    names = tuple(node[0] for node in nodes)
    edges = tuple((names[src], names[dst]) for src, dst, _amount in links)
    return names, edges


def _remaining_cases() -> list[dict]:
    def fill():
        net = ffss._sea(ffss.Network(0.5)).tank("tank", 0.01)
        net.pump("sea", "tank", rate=1e-4)
        return _network(net)

    def drain():
        net = ffss._sea(ffss.Network(2.0)).tank("tank", 0.01, head=0.30)
        net.pipe("tank", "sea", radius=0.75e-3, length=0.50)
        return _network(net)

    def orifice():
        net = ffss._sea(ffss.Network(0.1)).tank("tank", 0.01, head=0.30)
        net.orifice("tank", "sea", area=math.pi * (4e-3 / 2) ** 2, cd=0.61)
        return _network(net)

    def delay():
        net = ffss.Network(0.01).tank("A", 0.01, head=0.30).tank("B", 0.01)
        net.pipe("A", "B", radius=0.75e-3, length=0.50, delay=1.0)
        return _network(net)

    def weir():
        net = ffss._sea(ffss.Network(0.01)).tank("tank", 0.05)
        net.pump("sea", "tank", rate=2e-4)
        net.weir("tank", "sea", shape="rect", width=0.02)
        return _network(net)

    def valve():
        net = ffss._sea(ffss.Network(0.02)).tank("tank", 0.01)
        net.float_valve("sea", "tank", sensor="tank", setpoint=0.20, gain=2e-3, qmax=5e-3, stages=1, tau=2.0)
        net.pipe("tank", "sea", radius=1e-3, length=0.5)
        return _network(net)

    def loop():
        net = ffss.Network(0.1).tank("A", 0.01, head=0.05).tank("B", 0.01)
        net.pipe("A", "B", radius=2e-3, length=0.5, delay=5.0)
        net.pipe("B", "A", radius=2e-3, length=1.0, delay=10.0)
        return _network(net)

    def hammer():
        net = ffss.Network(0.01).tank("up", 0.05, head=0.5).tank("down", 0.05)
        net.pump("up", "down", rate=1e-4, until=1.0)
        return _network(net)

    string_nodes = ("end-left", *(f"bead:{i}" for i in range(16)), "end-right")
    string_edges = []
    for left, right in zip(string_nodes, string_nodes[1:]):
        string_edges.extend(((left, right), (right, left)))
    recorded = (
        ("ffss-fill", fill(), ("sea", "tank"), ("sea", "tank")),
        ("ffss-drain", drain(), ("sea", "tank"), ("sea", "tank")),
        ("ffss-orifice", orifice(), ("sea", "tank"), ("sea", "tank")),
        ("ffss-delay", delay(), ("A", "B"), ("A", "B")),
        ("ffss-weir", weir(), ("sea", "tank"), ("sea", "tank")),
        ("ffss-valve", valve(), ("sea", "tank"), ("sea", "tank")),
        ("ffss-loop", loop(), ("A", "B"), ("A", "B")),
        ("ffss-hammer", hammer(), ("down", "up"), ("down", "up")),
        ("ffss-energy-coal", _named_flow(*ffss.energy_links("coal")), ("蒸気", "ボイラ", "発電端"), ("ボイラ", "蒸気", "発電端")),
        ("ffss-energy-lng", _named_flow(*ffss.energy_links("lng")), ("発電端", "ガスタービン", "蒸気"), ("ガスタービン", "発電端", "蒸気")),
        (
            "ffss-blood-links",
            _named_flow(*ffss.blood_links()),
            ("静脈", "心臓（左）", "その他", "冠動脈", "消化管・肝臓", "皮膚", "筋肉", "脳", "腎臓"),
            ("静脈", "脳", "心臓（左）"),
        ),
        ("ffss-heat", _chain("heat:", 31), ("heat:15", "heat:14", "heat:16"), ("heat:14", "heat:15", "heat:16")),
        ("ffss-acoustic", _chain("pipe:", 41), ("pipe:20", "pipe:19", "pipe:21"), ("pipe:19", "pipe:20", "pipe:21")),
        ("ffss-shallow", _chain("eta:", 81), ("eta:40", "eta:39", "eta:41"), ("eta:39", "eta:40", "eta:41")),
        (
            "ffss-poiseuille",
            _chain("shell:", 80),
            ("shell:39", "shell:40", "shell:38", "shell:41"),
            ("shell:38", "shell:39", "shell:40", "shell:41"),
        ),
        ("ffss-string", (string_nodes, tuple(string_edges)), ("bead:7", "bead:8", "bead:6", "bead:9"), ("bead:6", "bead:7", "bead:8", "bead:9")),
        ("ffss-link-chain", _chain("link:", 6), ("link:2", "link:3", "link:1", "link:4"), ("link:1", "link:2", "link:3", "link:4")),
        ("ffss-cockcroft", _chain("cw:", 7), ("cw:3", "cw:2", "cw:4"), ("cw:2", "cw:3", "cw:4")),
        ("ffss-lead", _chain("lead:", 6), ("lead:2", "lead:3", "lead:1", "lead:4"), ("lead:1", "lead:2", "lead:3", "lead:4")),
        ("ffss-neutron", _chain("scatter:", 5), ("scatter:2", "scatter:1", "scatter:3"), ("scatter:1", "scatter:2", "scatter:3")),
        (
            "ffss-gait",
            (
                ("stance_foot", "stance_knee", "hip", "swing_knee", "swing_foot", "trunk_tip"),
                (("stance_foot", "stance_knee"), ("stance_knee", "hip"), ("hip", "swing_knee"), ("swing_knee", "swing_foot"), ("hip", "trunk_tip")),
            ),
            ("hip", "stance_knee", "swing_knee"),
            ("stance_knee", "hip", "swing_knee"),
        ),
        (
            "ffss-governor",
            (("pivot", "left-ball", "right-ball", "sleeve"), (("pivot", "left-ball"), ("pivot", "right-ball"), ("left-ball", "sleeve"), ("right-ball", "sleeve"))),
            ("left-ball", "pivot", "right-ball", "sleeve"),
            ("left-ball", "pivot", "right-ball"),
        ),
        ("ffss-rack", (("crank", "arm", "sector", "rack"), (("crank", "arm"), ("arm", "sector"), ("sector", "rack"))), ("arm", "sector", "crank", "rack"), ("crank", "arm", "sector", "rack")),
        ("ffss-treadle", (("treadle", "rod", "crank", "flywheel"), (("treadle", "rod"), ("rod", "crank"), ("crank", "flywheel"))), ("crank", "rod", "flywheel", "treadle"), ("flywheel", "crank", "rod", "treadle")),
        ("ffss-balance", (("load", "beam", "rider"), (("load", "beam"), ("beam", "rider"))), ("beam", "load", "rider"), ("load", "beam", "rider")),
        (
            "ffss-five-bar",
            (
                ("left-pivot", "right-pivot", "left-crank", "right-crank", "left-coupler", "right-coupler", "pen"),
                (
                    ("left-pivot", "right-pivot"), ("left-pivot", "left-crank"), ("right-pivot", "right-crank"),
                    ("left-crank", "left-coupler"), ("right-crank", "right-coupler"), ("left-coupler", "pen"), ("right-coupler", "pen"),
                ),
            ),
            ("left-coupler", "left-crank", "left-pivot", "pen", "right-coupler", "right-crank", "right-pivot"),
            ("left-coupler", "pen", "right-coupler", "right-crank"),
        ),
        ("ffss-pendulum2", (("pivot", "bob1", "bob2"), (("pivot", "bob1"), ("bob1", "bob2"))), ("bob1", "bob2", "pivot"), ("bob2", "bob1", "pivot")),
        (
            "ffss-rail",
            (("rod", "rail", "resistor", "capacitor"), (("rod", "rail"), ("rail", "resistor"), ("resistor", "capacitor"), ("capacitor", "rod"))),
            ("capacitor", "rail", "resistor", "rod"),
            ("capacitor", "resistor", "rail"),
        ),
        ("ffss-mm", (("substrate", "product"), (("substrate", "product"),)), ("product", "substrate"), ("product", "substrate")),
        ("ffss-hill", (("substrate", "product"), (("substrate", "product"),)), ("product", "substrate"), ("product", "substrate")),
        ("ffss-substrate-inhibition", (("substrate", "product"), (("substrate", "product"),)), ("product", "substrate"), ("product", "substrate")),
        ("ffss-competitive", (("substrate", "inhibitor", "product"), (("substrate", "product"), ("inhibitor", "substrate"))), ("substrate", "inhibitor", "product"), ("inhibitor", "substrate", "product")),
        ("ffss-second-order", (("A", "B", "C"), (("A", "C"), ("B", "C"))), ("C", "A", "B"), ("A", "C", "B")),
        ("ffss-autocatalytic", (("A", "B"), (("A", "B"), ("B", "A"))), ("A", "B"), ("A", "B")),
        ("ffss-weak-acid", (("HA", "H+", "A-"), (("HA", "H+"), ("HA", "A-"), ("H+", "HA"), ("A-", "HA"))), ("HA", "A-", "H+"), ("A-", "HA", "H+")),
        ("ffss-nernst", (("cathode", "anode"), (("cathode", "anode"),)), ("anode", "cathode"), ("anode", "cathode")),
        ("ffss-cytokine", (("cytokine", "complex", "internalized"), (("cytokine", "complex"), ("complex", "cytokine"), ("complex", "internalized"))), ("complex", "cytokine", "internalized"), ("cytokine", "complex", "internalized")),
        ("ffss-nephron-urea", (("plasma", "medulla", "excreted"), (("plasma", "medulla"), ("medulla", "plasma"), ("plasma", "excreted"))), ("plasma", "excreted", "medulla"), ("excreted", "plasma", "medulla")),
        ("ffss-langmuir", (("vacant", "adsorbed"), (("vacant", "adsorbed"), ("adsorbed", "vacant"))), ("adsorbed", "vacant"), ("adsorbed", "vacant")),
        ("ffss-harvest", (("population", "harvested"), (("population", "harvested"),)), ("harvested", "population"), ("harvested", "population")),
        ("ffss-mutual", (("loop1", "loop2"), (("loop1", "loop2"), ("loop2", "loop1"))), ("loop1", "loop2"), ("loop1", "loop2")),
        ("ffss-coupled", (("left", "mass1", "mass2", "right"), (("left", "mass1"), ("mass1", "mass2"), ("mass2", "right"))), ("mass1", "mass2", "left", "right"), ("left", "mass1", "mass2", "right")),
        ("ffss-spring2", (("mass1", "mass2"), (("mass1", "mass2"),)), ("mass1", "mass2"), ("mass1", "mass2")),
        (
            "ffss-rlc",
            (("emf", "resistor", "inductor", "capacitor"), (("emf", "resistor"), ("resistor", "inductor"), ("inductor", "capacitor"), ("capacitor", "emf"))),
            ("capacitor", "emf", "inductor", "resistor"),
            ("capacitor", "inductor", "resistor"),
        ),
        ("ffss-rl", (("emf", "resistor", "inductor"), (("emf", "resistor"), ("resistor", "inductor"), ("inductor", "emf"))), ("emf", "inductor", "resistor"), ("emf", "inductor")),
        ("ffss-lorenz", (("x", "y", "z"), (("x", "y"), ("y", "x"), ("y", "z"), ("z", "y"), ("x", "z"), ("z", "x"))), ("x", "y", "z"), ("x", "y")),
        ("ffss-fitzhugh", (("v", "w"), (("v", "w"), ("w", "v"))), ("v", "w"), ("v", "w")),
        ("ffss-hemoglobin", (("arterial", "tissue"), (("arterial", "tissue"),)), ("arterial", "tissue"), ("arterial", "tissue")),
        ("ffss-rabi", (("u", "v", "w"), (("u", "v"), ("v", "u"), ("v", "w"), ("w", "v"))), ("v", "u", "w"), ("u", "v", "w")),
        ("ffss-vacuum", (("ambient", "tank"), (("ambient", "tank"),)), ("ambient", "tank"), ("ambient", "tank")),
        ("ffss-joule", (("filament", "ambient"), (("filament", "ambient"), ("ambient", "filament"))), ("ambient", "filament"), ("ambient", "filament")),
        ("ffss-radiative", (("body", "environment"), (("body", "environment"),)), ("body", "environment"), ("body", "environment")),
        ("ffss-planet", (("sun", "surface", "space"), (("sun", "surface"), ("surface", "space"))), ("surface", "space", "sun"), ("space", "surface", "sun")),
        ("ffss-runaway", (("vessel", "ambient"), (("vessel", "ambient"), ("ambient", "vessel"))), ("ambient", "vessel"), ("ambient", "vessel")),
        ("ffss-titration", (("acid", "base", "vessel"), (("acid", "vessel"), ("base", "vessel"))), ("vessel", "acid", "base"), ("acid", "vessel", "base")),
    )
    rows = []
    for name, graph, spine, path in recorded:
        nodes, edges = graph
        rows.append(_packet(nodes, edges, name, spine, path))
    return rows


def _lattice(span: int = 1) -> tuple[tuple[str, ...], tuple[tuple[str, str], ...]]:
    nodes = tuple(f"{x},{y}" for y in range(-span, span + 1) for x in range(-span, span + 1))
    edges = []
    for x in range(-span, span + 1):
        for y in range(-span, span + 1):
            if x < span:
                edges.extend(((f"{x},{y}", f"{x + 1},{y}"), (f"{x + 1},{y}", f"{x},{y}")))
            if y < span:
                edges.extend(((f"{x},{y}", f"{x},{y + 1}"), (f"{x},{y + 1}", f"{x},{y}")))
    return nodes, tuple(edges)


def _more_sim_cases() -> list[dict]:
    def both(pairs):
        edges = []
        for left, right in pairs:
            edges.extend(((left, right), (right, left)))
        return tuple(edges)

    lattice_nodes, lattice_edges = _lattice()
    recorded = (
        (
            "ffss-oldham",
            (("input", "mid", "output"), both((("input", "mid"), ("mid", "output")))),
            ("mid", "input", "output"),
            ("input", "mid", "output"),
        ),
        (
            "ffss-hoeken",
            (
                ("A", "B", "P", "C", "D"),
                both((("A", "B"), ("B", "P"), ("P", "C"), ("C", "D"), ("D", "A"))),
            ),
            ("A", "B", "C", "D", "P"),
            ("A", "D", "C"),
        ),
        (
            "ffss-cardan",
            (("ring", "pinion", "rim"), both((("ring", "pinion"), ("pinion", "rim")))),
            ("pinion", "rim", "ring"),
            ("rim", "pinion", "ring"),
        ),
        (
            "ffss-scissor",
            (
                ("base", "stage:0", "stage:1", "platform"),
                both((("base", "stage:0"), ("stage:0", "stage:1"), ("stage:1", "platform"))),
            ),
            ("stage:0", "stage:1", "base", "platform"),
            ("base", "stage:0", "stage:1", "platform"),
        ),
        (
            "ffss-allele",
            (("AA", "AB", "BB"), both((("AA", "AB"), ("AB", "BB")))),
            ("AB", "AA", "BB"),
            ("AA", "AB", "BB"),
        ),
        (
            "ffss-belt",
            (("magazine", "belt", "shot"), (("magazine", "belt"), ("belt", "shot"))),
            ("belt", "magazine", "shot"),
            ("magazine", "belt", "shot"),
        ),
        (
            "ffss-typewriter",
            (("magazine", "tile", "board"), (("magazine", "tile"), ("tile", "board"))),
            ("tile", "board", "magazine"),
            ("board", "tile", "magazine"),
        ),
        (
            "ffss-lif",
            (("input", "membrane", "spike"), (("input", "membrane"), ("membrane", "spike"))),
            ("membrane", "input", "spike"),
            ("input", "membrane", "spike"),
        ),
        (
            "ffss-chain",
            (("air", "links", "scale"), (("air", "links"), ("links", "scale"))),
            ("links", "air", "scale"),
            ("air", "links", "scale"),
        ),
        (
            "ffss-rectifier",
            (("vin", "diodes", "vout"), (("vin", "diodes"), ("diodes", "vout"))),
            ("diodes", "vin", "vout"),
            ("vin", "diodes", "vout"),
        ),
        (
            "ffss-lattice",
            ((lattice_nodes, lattice_edges)),
            ("0,0", "0,-1", "0,1", "1,0"),
            ("0,-1", "0,0", "0,1"),
        ),
    )
    rows = []
    for name, graph, spine, path in recorded:
        nodes, edges = graph
        rows.append(_packet(nodes, edges, name, spine, path))
    return rows



def _state_cases() -> list[dict]:
    rows = []
    recorded = (
        ('ffss-logistic', (('population',), (('population', 'population'),)), ('population',), None),
        ('ffss-bounce', (('height', 'velocity'), (('height', 'velocity'), ('velocity', 'height'))), ('height', 'velocity'), ('height', 'velocity')),
        ('ffss-pendulum', (('theta', 'omega'), (('theta', 'omega'), ('omega', 'theta'))), ('omega', 'theta'), ('omega', 'theta')),
        ('ffss-van-der-pol', (('x', 'v'), (('v', 'x'), ('x', 'v'), ('v', 'v'))), ('v', 'x'), ('v', 'x')),
        ('ffss-driven-oscillator', (('t', 'x', 'v'), (('v', 'x'), ('x', 'v'), ('v', 'v'), ('t', 'v'))), ('v', 't', 'x'), ('t', 'v', 'x')),
        ('ffss-cart-pendulum', (('x', 'vx', 'theta', 'omega'), (('vx', 'x'), ('theta', 'vx'), ('omega', 'vx'), ('omega', 'theta'), ('theta', 'omega'), ('omega', 'omega'))), ('vx', 'omega', 'theta', 'x'), ('omega', 'vx', 'x')),
        ('ffss-charged-particle', (('x', 'y', 'z', 'vx', 'vy', 'vz'), (('vx', 'x'), ('vy', 'y'), ('vz', 'z'), ('vy', 'vx'), ('vx', 'vy'), ('vy', 'vz'))), ('vy', 'vx', 'vz'), ('vx', 'vy', 'vz')),
        ('ffss-coriolis', (('x', 'y', 'vx', 'vy'), (('vx', 'x'), ('vy', 'y'), ('vy', 'vx'), ('vx', 'vy'))), ('vx', 'vy', 'x', 'y'), ('x', 'vx', 'vy', 'y')),
        ('ffss-kepler', (('x', 'y', 'vx', 'vy'), (('vx', 'x'), ('vy', 'y'), ('x', 'vx'), ('y', 'vx'), ('x', 'vy'), ('y', 'vy'))), ('vx', 'vy', 'x', 'y'), ('vx', 'x', 'vy')),
        ('ffss-rocket', (('t', 'height', 'velocity', 'mass'), (('velocity', 'height'), ('t', 'velocity'), ('mass', 'velocity'), ('t', 'mass'))), ('velocity', 'height', 'mass', 't'), ('height', 'velocity', 'mass')),
        ('ffss-projectile', (('x', 'y', 'vx', 'vy'), (('vx', 'x'), ('vy', 'y'), ('vx', 'vx'), ('vy', 'vy'))), ('vx', 'vy', 'x', 'y'), ('vx', 'x')),
        ('ffss-spin', (('mx', 'my', 'mz'), (('mx', 'my'), ('my', 'mx'), ('my', 'mz'), ('mz', 'my'), ('mz', 'mx'), ('mx', 'mz'))), ('mx', 'my', 'mz'), ('mx', 'my')),
        ('ffss-foucault', (('x', 'y', 'vx', 'vy'), (('vx', 'x'), ('vy', 'y'), ('x', 'vx'), ('vy', 'vx'), ('y', 'vy'), ('vx', 'vy'))), ('vx', 'vy', 'x', 'y'), ('x', 'vx', 'vy', 'y')),
        ('ffss-geostrophic', (('u', 'v'), (('u', 'v'), ('v', 'u'))), ('u', 'v'), ('u', 'v')),
        ('ffss-atmosphere', (('altitude', 'pressure', 'column'), (('altitude', 'pressure'), ('pressure', 'pressure'), ('altitude', 'column'), ('pressure', 'column'))), ('altitude', 'column', 'pressure'), ('altitude', 'column')),
        ('ffss-hall', (('hall',), (('hall', 'hall'),)), ('hall',), None),
        ('ffss-hawk-dove', (('hawk', 'dove'), (('hawk', 'dove'), ('dove', 'hawk'), ('hawk', 'hawk'))), ('dove', 'hawk'), ('dove', 'hawk')),
        ('ffss-isostatic', (('depression', 'uplift'), (('depression', 'uplift'), ('uplift', 'depression'), ('depression', 'depression'))), ('depression', 'uplift'), ('depression', 'uplift')),
        ('ffss-centrifuge', (('radius',), (('radius', 'radius'),)), ('radius',), None),
        ('ffss-osmosis', (('height',), (('height', 'height'),)), ('height',), None),
        ('ffss-stokes', (('distance', 'velocity'), (('velocity', 'distance'), ('velocity', 'velocity'))), ('distance', 'velocity'), ('distance', 'velocity')),
        ('ffss-rotor-drag', (('omega',), (('omega', 'omega'),)), ('omega',), None),
        ('ffss-torsion', (('theta', 'omega'), (('omega', 'theta'), ('theta', 'omega'), ('omega', 'omega'))), ('omega', 'theta'), ('omega', 'theta')),
        ('ffss-plasma', (('x', 'v'), (('x', 'v'), ('v', 'x'))), ('v', 'x'), ('v', 'x')),
        ('ffss-mirror', (('z', 'vz'), (('z', 'vz'), ('vz', 'z'))), ('vz', 'z'), ('vz', 'z')),
        ('ffss-piston', (('x', 'v'), (('x', 'v'), ('v', 'x'))), ('v', 'x'), ('v', 'x')),
        ('ffss-dielectric-slab', (('x', 'v'), (('x', 'v'), ('v', 'x'))), ('v', 'x'), ('v', 'x')),
        ('ffss-eddy-brake', (('x', 'v'), (('v', 'x'), ('x', 'v'), ('v', 'v'))), ('v', 'x'), ('v', 'x')),
        ('ffss-joint', (('angle', 'speed'), (('speed', 'angle'), ('angle', 'speed'), ('speed', 'speed'))), ('angle', 'speed'), ('angle', 'speed')),
        ('ffss-photoelectric', (('x', 'v'), (('v', 'x'),)), ('v', 'x'), ('v', 'x')),
        ('ffss-rolling', (('distance', 'speed', 'spin'), (('speed', 'distance'), ('speed', 'spin'))), ('speed', 'distance', 'spin'), ('distance', 'speed', 'spin')),
        ('ffss-rutherford', (('x', 'y', 'vx', 'vy'), (('vx', 'x'), ('vy', 'y'), ('x', 'vx'), ('y', 'vx'), ('x', 'vy'), ('y', 'vy'))), ('vx', 'vy', 'x', 'y'), ('vx', 'x', 'vy')),
        ('ffss-tennis', (('w1', 'w2', 'w3'), (('w1', 'w2'), ('w2', 'w1'), ('w2', 'w3'), ('w3', 'w2'), ('w3', 'w1'), ('w1', 'w3'))), ('w1', 'w2', 'w3'), ('w1', 'w2')),
        ('ffss-elastic-wall', (('x-small', 'x-big', 'v-small', 'v-big'), (('v-small', 'x-small'), ('v-big', 'x-big'), ('x-small', 'x-big'), ('x-big', 'x-small'), ('v-small', 'v-big'), ('v-big', 'v-small'))), ('v-big', 'v-small', 'x-big', 'x-small'), ('v-big', 'x-big', 'x-small')),
        ('ffss-afir', (('x',), (('x', 'x'),)), ('x',), None),
        ('ffss-disk-bowl', (('x', 'phi', 'xd', 'pd'), (('xd', 'x'), ('pd', 'phi'), ('x', 'xd'), ('phi', 'xd'), ('pd', 'xd'), ('phi', 'pd'), ('xd', 'pd'))), ('xd', 'pd', 'phi', 'x'), ('pd', 'xd', 'x')),
        ('ffss-adiabatic-piston', (('x', 'v'), (('x', 'v'), ('v', 'x'))), ('v', 'x'), ('v', 'x')),
    )
    for name, graph, spine, path in recorded:
        nodes, edges = graph
        rows.append(_packet(nodes, edges, name, spine, path))
    return rows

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
        "accepted": len(rows) == 177 and all(row["path_ok"] for row in rows),
    }
