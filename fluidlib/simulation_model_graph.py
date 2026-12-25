"""Typed model graphs for every simulation, ready for ONTO centrality.

Each FluidFullSpeedSimulation experiment and each ``*_sim`` model is one
or more graphs of named parts. Graphs already accepted by the centrality
spine are reused. New graphs name the parts the simulation actually
couples. ONTO scores the stored collection. This module does not recompute
centrality.
"""

from __future__ import annotations

from fluidlib.centrality_spine_sim import cases


def _both(pairs):
    edges = []
    for left, right in pairs:
        edges.extend(((left, right), (right, left)))
    return tuple(edges)


def _chain(prefix: str, count: int):
    nodes = tuple(f"{prefix}{index}" for index in range(count))
    edges = []
    for left, right in zip(nodes, nodes[1:]):
        edges.extend(((left, right), (right, left)))
    return nodes, tuple(edges)


# Simulation modules whose model is already a centrality-spine case.
CASE_MODULES = {
    "acid_base_titration_sim": ("ffss-titration",),
    "acoustic_pipe_sim": ("ffss-acoustic",),
    "allele_selection_sim": ("ffss-allele",),
    "autocatalytic_reaction_sim": ("ffss-autocatalytic",),
    "bateman_decay_sim": ("ffss-bateman",),
    "belt_launcher_sim": ("ffss-belt",),
    "bernoulli_bodies_sim": ("ffss-bernoulli",),
    "bernoulli_gripper_sim": ("ffss-gripper",),
    "brusselator_sim": ("ffss-brusselator",),
    "chemostat_sim": ("ffss-chemostat",),
    "classical_mechanisms_sim": ("ffss-governor", "ffss-rack", "ffss-treadle", "ffss-balance"),
    "cockcroft_walton_sim": ("ffss-cockcroft",),
    "competitive_inhibition_sim": ("ffss-competitive",),
    "competitive_lotka_volterra_sim": ("ffss-compete",),
    "conductor_rail_sim": ("ffss-rail",),
    "consecutive_reaction_sim": ("ffss-consecutive",),
    "coupled_modes_sim": ("ffss-coupled",),
    "cytokine_receptor_sim": ("ffss-cytokine",),
    "donnan_equilibrium_sim": ("ffss-donnan",),
    "double_pendulum_sim": ("ffss-pendulum2",),
    "facilitated_transport_sim": ("ffss-facilitated",),
    "falling_chain_sim": ("ffss-chain",),
    "famous_circuits_sim": ("ffss-wheatstone-bridge", "ffss-rectifier"),
    "fitzhugh_nagumo_sim": ("ffss-fitzhugh",),
    "geared_five_bar_sim": ("ffss-five-bar",),
    "gene_expression_sim": ("ffss-gene",),
    "genetic_toggle_sim": ("ffss-toggle",),
    "heat_diffusion_1d_sim": ("ffss-heat",),
    "hemoglobin_bohr_sim": ("ffss-hemoglobin",),
    "henry_partition_sim": ("ffss-henry",),
    "hill_kinetics_sim": ("ffss-hill",),
    "immune_feedback_sim": ("ffss-immune",),
    "joule_radiative_sim": ("ffss-joule",),
    "langmuir_adsorption_sim": ("ffss-langmuir",),
    "lattice_walk_sim": ("ffss-lattice",),
    "leaky_integrate_fire_sim": ("ffss-lif",),
    "lif_neuron_sim": ("ffss-lif",),
    "logistic_harvesting_sim": ("ffss-harvest",),
    "lorenz_convection_sim": ("ffss-lorenz",),
    "michaelis_menten_sim": ("ffss-mm",),
    "mutual_inductance_sim": ("ffss-mutual",),
    "nephron_urea_sim": ("ffss-nephron-urea",),
    "nernst_cell_sim": ("ffss-nernst",),
    "pharmacokinetics_sim": ("ffss-pk",),
    "planetary_energy_balance_sim": ("ffss-planet",),
    "poiseuille_flow_sim": ("ffss-poiseuille",),
    "predator_prey_sim": ("ffss-predator",),
    "rabi_oscillation_sim": ("ffss-rabi",),
    "radiation_shield_sim": ("ffss-lead", "ffss-neutron"),
    "radiative_cooling_sim": ("ffss-radiative",),
    "reversible_reaction_sim": ("ffss-reversible",),
    "rl_transient_sim": ("ffss-rl",),
    "rlc_circuit_sim": ("ffss-rlc",),
    "rotation_line_mechanisms_sim": ("ffss-oldham", "ffss-hoeken", "ffss-cardan", "ffss-scissor"),
    "second_order_reaction_sim": ("ffss-second-order",),
    "shallow_water_sim": ("ffss-shallow",),
    "sir_epidemic_sim": ("ffss-sir",),
    "substrate_inhibition_sim": ("ffss-substrate-inhibition",),
    "thermal_runaway_sim": ("ffss-runaway",),
    "two_body_spring_sim": ("ffss-spring2",),
    "two_body_thermal_sim": ("ffss-thermal2",),
    "two_stage_rc_sim": ("ffss-rc2",),
    "typewriter_sim": ("ffss-typewriter",),
    "vacuum_fill_sim": ("ffss-vacuum",),
    "vibrating_string_sim": ("ffss-string",),
    "weak_acid_equilibrium_sim": ("ffss-weak-acid",),
}


def _new_graphs():
    heat = _chain("atm:", 5)
    maxwell = (
        ("source", "e-field", "b-field", "observer"),
        (("source", "e-field"), ("source", "b-field"), ("e-field", "b-field"), ("e-field", "observer"), ("b-field", "observer")),
    )
    schrodinger = _chain("psi:", 5)
    fresnel = (
        ("source", "edge", "screen"),
        (("source", "edge"), ("edge", "screen")),
    )
    rows = (
        ("ffss-adiabatic-piston", "adiabatic_piston_sim", ("gas", "piston", "ambient"), _both((("gas", "piston"), ("piston", "ambient")))),
        ("ffss-afir", "afir_model_sim", ("reactant", "bias", "product"), (("reactant", "bias"), ("bias", "product"))),
        ("ffss-apollonius", "apollonius_sim", ("focus-a", "focus-b", "circle"), _both((("focus-a", "circle"), ("focus-b", "circle"), ("focus-a", "focus-b")))),
        ("ffss-atmosphere", "atmospheric_profile_sim", heat[0], heat[1]),
        ("ffss-bounce", "bouncing_ball_sim", ("drop", "impact", "rebound"), (("drop", "impact"), ("impact", "rebound"))),
        ("ffss-bragg", "bragg_diffraction_sim", ("source", "planes", "detector"), (("source", "planes"), ("planes", "detector"))),
        ("ffss-cart-pendulum", "cart_pendulum_sim", ("rail", "cart", "pivot", "bob"), _both((("rail", "cart"), ("cart", "pivot"), ("pivot", "bob")))),
        ("ffss-charged-particle", "charged_particle_em_sim", ("particle", "electric", "magnetic"), _both((("particle", "electric"), ("particle", "magnetic"), ("electric", "magnetic")))),
        ("ffss-concentration", "concentration_particles_sim", ("solute", "solvent", "solution"), (("solute", "solution"), ("solvent", "solution"))),
        ("ffss-coriolis", "coriolis_deflection_sim", ("earth", "mass", "velocity"), _both((("earth", "mass"), ("mass", "velocity")))),
        ("ffss-driven-oscillator", "damped_driven_oscillator_sim", ("drive", "mass", "damper"), (("drive", "mass"), ("mass", "damper"), ("damper", "mass"))),
        ("ffss-breakdown", "dielectric_breakdown_sim", ("anode", "gap", "cathode"), (("anode", "gap"), ("gap", "cathode"))),
        ("ffss-dielectric-slab", "dielectric_capacitor_sim", ("plate-a", "slab", "plate-b"), _both((("plate-a", "slab"), ("slab", "plate-b")))),
        ("ffss-doppler", "doppler_shift_sim", ("source", "wavefront", "observer"), (("source", "wavefront"), ("wavefront", "observer"))),
        ("ffss-double-slit", "double_slit_sim", ("source", "slit-a", "slit-b", "screen"), (("source", "slit-a"), ("source", "slit-b"), ("slit-a", "screen"), ("slit-b", "screen"))),
        ("ffss-eddy-brake", "eddy_brake_sim", ("loop", "field", "brake"), _both((("loop", "field"), ("field", "brake")))),
        ("ffss-einstein", "einstein_predictions_sim", ("clock", "observer", "horizon", "shadow"), (("clock", "observer"), ("horizon", "shadow"))),
        ("ffss-elastic-wall", "elastic_wall_collisions_sim", ("body-a", "body-b", "wall"), _both((("body-a", "body-b"), ("body-a", "wall"), ("body-b", "wall")))),
        ("ffss-epicycle", "epicycle_fourier_sim", ("deferent", "epicycle", "mars"), (("deferent", "epicycle"), ("epicycle", "mars"))),
        ("ffss-etch", "etch_sketch_sim", ("dial-x", "stylus", "dial-y"), _both((("dial-x", "stylus"), ("dial-y", "stylus")))),
        ("ffss-faraday", "faraday_induction_sim", ("magnet", "coil", "current"), (("magnet", "coil"), ("coil", "current"))),
        ("ffss-fermat", "fermat_refraction_sim", ("source", "interface", "observer"), (("source", "interface"), ("interface", "observer"))),
        ("ffss-wave-return", "five_magic_experiments_sim", ("outward", "jolt", "refocus"), (("outward", "jolt"), ("jolt", "refocus"))),
        ("ffss-salt-crystal", "five_magic_experiments_sim", ("brine", "crystal", "cube"), (("brine", "crystal"), ("crystal", "cube"))),
        ("ffss-tear", "five_magic_experiments_sim", ("tool", "crack"), (("tool", "crack"),)),
        ("ffss-snap", "five_magic_experiments_sim", ("relaxing", "released"), (("relaxing", "released"),)),
        ("ffss-foucault", "foucault_pendulum_sim", ("earth", "pivot", "bob"), _both((("earth", "pivot"), ("pivot", "bob")))),
        ("ffss-fourier-square", "fourier_square_sim", ("mode-1", "mode-3", "square"), (("mode-1", "square"), ("mode-3", "square"))),
        ("ffss-fresnel", "fresnel_diffraction_sim", fresnel[0], fresnel[1]),
        ("ffss-gamma", "gamma_quadrature_sim", ("integrand", "panels", "value"), (("integrand", "panels"), ("panels", "value"))),
        ("ffss-geostrophic", "geostrophic_adjustment_sim", ("pressure", "wind", "coriolis"), _both((("pressure", "wind"), ("wind", "coriolis")))),
        ("ffss-golden-spiral", "golden_spiral_sim", ("seed", "turn", "radius"), (("seed", "turn"), ("turn", "radius"))),
        ("ffss-gorkov", "gorkov_acoustic_trap_sim", ("wave", "trap", "particle"), (("wave", "trap"), ("trap", "particle"))),
        ("ffss-hall", "hall_effect_sim", ("current", "field", "hall"), (("current", "hall"), ("field", "hall"))),
        ("ffss-harmonic", "harmonic_addition_sim", ("tone-a", "tone-b", "sum"), (("tone-a", "sum"), ("tone-b", "sum"))),
        ("ffss-hydrogen", "hydrogen_orbital_sim", ("nucleus", "orbital"), (("nucleus", "orbital"),)),
        ("ffss-isostatic", "isostatic_rebound_sim", ("ice", "crust", "mantle"), _both((("ice", "crust"), ("crust", "mantle")))),
        ("ffss-jacobian", "jacobian_hessian_sim", ("start", "iterate", "minimum"), (("start", "iterate"), ("iterate", "minimum"))),
        ("ffss-joint", "joint_step_sim", ("command", "joint", "arm"), (("command", "joint"), ("joint", "arm"))),
        ("ffss-kepler", "kepler_orbit_sim", ("focus", "planet"), _both((("focus", "planet"),))),
        ("ffss-klein-gordon", "klein_gordon_packet_sim", ("packet", "medium"), _both((("packet", "medium"),))),
        ("ffss-disk-bowl", "lagrangian_disk_bowl_sim", ("bowl", "disk", "rim"), _both((("bowl", "disk"), ("disk", "rim")))),
        ("ffss-logistic", "logistic_growth_sim", ("population", "capacity"), (("population", "capacity"), ("capacity", "population"))),
        ("ffss-mirror", "magnetic_mirror_sim", ("coil", "field", "particle"), (("coil", "field"), ("field", "particle"))),
        ("ffss-maxwell", "maxwell_vacuum_wave_sim", maxwell[0], maxwell[1]),
        ("ffss-auxetic", "negative_poisson_sim", ("lattice", "load"), _both((("lattice", "load"),))),
        ("ffss-pendulum", "nonlinear_pendulum_sim", ("pivot", "bob"), _both((("pivot", "bob"),))),
        ("ffss-osmosis", "osmotic_pressure_sim", ("solvent", "membrane", "solution"), _both((("solvent", "membrane"), ("membrane", "solution")))),
        ("ffss-photoelectric", "photoelectric_effect_sim", ("photon", "metal", "electron"), (("photon", "metal"), ("metal", "electron"))),
        ("ffss-pickup", "pickup_bed_drag_sim", ("bed", "wake", "tailgate"), (("bed", "wake"), ("wake", "tailgate"))),
        ("ffss-plasma", "plasma_oscillation_sim", ("electron", "ion"), _both((("electron", "ion"),))),
        ("ffss-radar", "radar_echo_sim", ("transmitter", "target", "echo"), (("transmitter", "target"), ("target", "echo"))),
        ("ffss-hawk-dove", "replicator_hawk_dove_sim", ("hawk", "dove"), _both((("hawk", "dove"),))),
        ("ffss-residue", "residue_theorem_sim", ("contour", "pole"), (("contour", "pole"),)),
        ("ffss-rigid-body", "rigid_body_6dof_sim", ("body", "force", "torque"), (("force", "body"), ("torque", "body"))),
        ("ffss-rocket", "rocket_ascent_sim", ("ground", "rocket", "exhaust"), (("ground", "rocket"), ("rocket", "exhaust"))),
        ("ffss-rolling", "rolling_incline_sim", ("incline", "body"), _both((("incline", "body"),))),
        ("ffss-rotor-drag", "rotational_drag_sim", ("rotor", "fluid"), _both((("rotor", "fluid"),))),
        ("ffss-rutherford", "rutherford_scattering_sim", ("nucleus", "alpha", "screen"), (("nucleus", "alpha"), ("alpha", "screen"))),
        ("ffss-schrodinger", "schrodinger_packet_sim", schrodinger[0], schrodinger[1]),
        ("ffss-single-slit", "single_slit_sim", ("source", "slit", "screen"), (("source", "slit"), ("slit", "screen"))),
        ("ffss-sphere-area", "sphere_area_element_sim", ("pole", "patch", "sphere"), (("pole", "patch"), ("patch", "sphere"))),
        ("ffss-spin", "spin_precession_sim", ("field", "spin"), _both((("field", "spin"),))),
        ("ffss-stokes", "stokes_settling_sim", ("sphere", "fluid"), _both((("sphere", "fluid"),))),
        ("ffss-swing-pump", "swing_pump_sim", ("handle", "pump", "tank"), (("handle", "pump"), ("pump", "tank"))),
        ("ffss-symbolic-wave", "symbolic_syntax_sim", ("wavelength", "wave-number", "phase"), (("wavelength", "wave-number"), ("wave-number", "phase"))),
        ("ffss-higgs", "symbolic_syntax_sim", ("minus-vev", "origin", "plus-vev"), (("minus-vev", "origin"), ("origin", "plus-vev"))),
        ("ffss-taut-string", "taut_string_sim", ("left", "ball", "right"), _both((("left", "ball"), ("ball", "right")))),
        ("ffss-tennis", "tennis_racket_sim", ("axis-1", "axis-2", "axis-3"), _both((("axis-1", "axis-2"), ("axis-2", "axis-3"), ("axis-3", "axis-1")))),
        ("ffss-tetris", "tetris_board_sim", ("board", "piece"), (("piece", "board"),)),
        ("ffss-torsion", "torsion_pendulum_sim", ("wire", "disk"), _both((("wire", "disk"),))),
        ("ffss-ultracentrifuge", "ultracentrifuge_sim", ("axis", "particle", "wall"), (("axis", "particle"), ("particle", "wall"))),
        ("ffss-unit-circle", "unit_circle_projection_sim", ("angle", "cosine", "sine"), (("angle", "cosine"), ("angle", "sine"))),
        ("ffss-van-der-pol", "van_der_pol_sim", ("position", "velocity"), _both((("position", "velocity"),))),
        ("ffss-van-der-waals", "van_der_waals_sim", ("piston", "gas"), _both((("piston", "gas"),))),
        ("ffss-vicsek", "vicsek_flocking_sim", ("particle", "neighbors"), _both((("particle", "neighbors"),))),
        ("ffss-projectile", "viscous_projectile_sim", ("launch", "drag", "ground"), (("launch", "drag"), ("drag", "ground"))),
        ("ffss-watt", "watt_balance_sim", ("coil", "weight", "current"), (("current", "coil"), ("coil", "weight"))),
        ("ffss-stokes-rim", "six_post_sim", ("rim", "field"), (("rim", "field"),)),
        ("ffss-gauss", "six_post_sim", ("volume", "boundary"), (("volume", "boundary"),)),
        ("ffss-laplace", "six_post_sim", ("line", "integral"), (("line", "integral"),)),
        ("ffss-triangle-wave", "six_post_sim", ("harmonic", "triangle"), (("harmonic", "triangle"),)),
        ("ffss-guide-vanes", "six_post_sim", ("vanes", "runner"), (("vanes", "runner"),)),
        ("ffss-root-chamber", "six_post_sim", ("root", "chamber"), (("root", "chamber"),)),
        ("ffss-flux", "seven_post_sim", ("loop", "flux"), (("loop", "flux"),)),
        ("ffss-light-bend", "seven_post_sim", ("mass", "ray"), (("mass", "ray"),)),
        ("ffss-cam-train", "seven_post_sim", ("ring", "cam"), (("ring", "cam"),)),
        ("ffss-quintic", "seven_post_sim", ("start", "mid", "end"), (("start", "mid"), ("mid", "end"))),
        ("ffss-softmax", "seven_post_sim", ("logit", "probability"), (("logit", "probability"),)),
        ("ffss-attention", "seven_post_sim", ("query", "key", "value"), (("query", "key"), ("key", "value"))),
        ("ffss-synapse", "seven_post_sim", ("pre", "synapse", "post"), (("pre", "synapse"), ("synapse", "post"))),
        ("ffss-boot", "situation_transition_sim", ("power", "cpu", "memory", "desktop"), (("power", "cpu"), ("cpu", "memory"), ("memory", "desktop"))),
        ("ffss-line-hop", "situation_transition_sim", ("phone", "wifi", "fiber", "server", "screen"), (("phone", "wifi"), ("wifi", "fiber"), ("fiber", "server"), ("server", "screen"))),
        ("ffss-ic-card", "situation_transition_sim", ("approach", "flux", "gate", "fare"), (("approach", "flux"), ("flux", "gate"), ("gate", "fare"))),
        ("ffss-stave-frame", "stave_church_sim", ("stone", "beam", "post"), (("stone", "beam"), ("beam", "post"))),
        ("ffss-stave-wall", "stave_church_sim", ("board", "seam", "scale"), (("board", "seam"), ("scale", "seam"))),
        ("ffss-stave-roof", "stave_church_sim", ("snow", "pitch", "friction"), (("snow", "pitch"), ("pitch", "friction"))),
    )
    return [
        {"name": name, "module": module, "nodes": nodes, "edges": edges, "source": "simulation"}
        for name, module, nodes, edges in rows
    ]


def models() -> list[dict]:
    """Return one record per simulation model graph."""
    catalog = {case["name"]: case for case in cases()}
    claimed = {name for names in CASE_MODULES.values() for name in names}
    records = []
    seen = set()
    for module, names in CASE_MODULES.items():
        for name in names:
            if name in seen:
                continue
            seen.add(name)
            case = catalog[name]
            nodes = case.get("nodes")
            if nodes is None:
                nodes = tuple(sorted({node for edge in case["edges"] for node in edge}))
            records.append({
                "name": name,
                "module": module,
                "nodes": tuple(nodes),
                "edges": tuple(tuple(edge) for edge in case["edges"]),
                "source": "centrality-spine",
            })
    records.extend(_new_graphs())
    for case in cases():
        if case["name"] in claimed or case["name"] == "bridge":
            continue
        nodes = case.get("nodes")
        if nodes is None:
            nodes = tuple(sorted({node for edge in case["edges"] for node in edge}))
        records.append({
            "name": case["name"],
            "module": "ffss",
            "nodes": tuple(nodes),
            "edges": tuple(tuple(edge) for edge in case["edges"]),
            "source": "centrality-spine",
        })
    return records


def covered_modules() -> tuple[str, ...]:
    """Simulation modules that have at least one model graph."""
    names = set(CASE_MODULES)
    names.update(row["module"] for row in _new_graphs())
    return tuple(sorted(names))
