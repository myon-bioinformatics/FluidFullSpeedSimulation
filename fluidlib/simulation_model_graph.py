"""Typed model graphs for every simulation, ready for ONTO centrality.

Each FluidFullSpeedSimulation experiment and each ``*_sim`` model is one
or more graphs of named parts. Graphs already accepted by the centrality
spine are reused. New graphs name the parts the simulation actually
couples. ONTO scores the stored collection. This module does not recompute
centrality.
"""

from __future__ import annotations

from fluidlib.centrality_spine_sim import _both, _chain, cases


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
    "adiabatic_piston_sim": ("ffss-adiabatic-piston",),
    "afir_model_sim": ("ffss-afir",),
    "atmospheric_profile_sim": ("ffss-atmosphere",),
    "bouncing_ball_sim": ("ffss-bounce",),
    "cart_pendulum_sim": ("ffss-cart-pendulum",),
    "charged_particle_em_sim": ("ffss-charged-particle",),
    "coriolis_deflection_sim": ("ffss-coriolis",),
    "damped_driven_oscillator_sim": ("ffss-driven-oscillator",),
    "dielectric_capacitor_sim": ("ffss-dielectric-slab",),
    "eddy_brake_sim": ("ffss-eddy-brake",),
    "elastic_wall_collisions_sim": ("ffss-elastic-wall",),
    "foucault_pendulum_sim": ("ffss-foucault",),
    "geostrophic_adjustment_sim": ("ffss-geostrophic",),
    "hall_effect_sim": ("ffss-hall",),
    "isostatic_rebound_sim": ("ffss-isostatic",),
    "joint_step_sim": ("ffss-joint",),
    "kepler_orbit_sim": ("ffss-kepler",),
    "lagrangian_disk_bowl_sim": ("ffss-disk-bowl",),
    "logistic_growth_sim": ("ffss-logistic",),
    "magnetic_mirror_sim": ("ffss-mirror",),
    "nonlinear_pendulum_sim": ("ffss-pendulum",),
    "osmotic_pressure_sim": ("ffss-osmosis",),
    "photoelectric_effect_sim": ("ffss-photoelectric",),
    "plasma_oscillation_sim": ("ffss-plasma",),
    "replicator_hawk_dove_sim": ("ffss-hawk-dove",),
    "rocket_ascent_sim": ("ffss-rocket",),
    "rolling_incline_sim": ("ffss-rolling",),
    "rotational_drag_sim": ("ffss-rotor-drag",),
    "rutherford_scattering_sim": ("ffss-rutherford",),
    "spin_precession_sim": ("ffss-spin",),
    "stokes_settling_sim": ("ffss-stokes",),
    "tennis_racket_sim": ("ffss-tennis",),
    "torsion_pendulum_sim": ("ffss-torsion",),
    "ultracentrifuge_sim": ("ffss-centrifuge",),
    "van_der_pol_sim": ("ffss-van-der-pol",),
    "viscous_projectile_sim": ("ffss-projectile",),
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
        ("ffss-apollonius", "apollonius_sim", ("focus-a", "focus-b", "circle"), _both((("focus-a", "circle"), ("focus-b", "circle"), ("focus-a", "focus-b")))),
        ("ffss-ballot", "ballot_lead_sim", ("ballot", "lead", "tie"), (("ballot", "lead"), ("lead", "tie"))),
        ("ffss-bragg", "bragg_diffraction_sim", ("source", "planes", "detector"), (("source", "planes"), ("planes", "detector"))),
        ("ffss-cyclic-quantum-walk", "cyclotomic_orbit_sim",
         ("sites", "initial-site", "hopping-rate", "time", "amplitudes", "bloch-energies", "bloch-state",
          "probabilities", "norm-error", "bloch-error"),
         (("sites", "amplitudes"), ("initial-site", "amplitudes"), ("hopping-rate", "amplitudes"),
          ("time", "amplitudes"), ("amplitudes", "amplitudes"), ("sites", "bloch-energies"),
          ("hopping-rate", "bloch-energies"), ("bloch-energies", "bloch-state"),
          ("initial-site", "bloch-state"), ("time", "bloch-state"),
          ("amplitudes", "probabilities"), ("probabilities", "norm-error"),
          ("amplitudes", "bloch-error"), ("bloch-state", "bloch-error"))),
        ("ffss-complex-monomial-orbit", "cyclotomic_orbit_sim",
         ("initial-vector", "permutation", "phase-indices", "order-m", "coordinates", "norm-error", "return-step"),
         (("initial-vector", "coordinates"), ("permutation", "coordinates"), ("phase-indices", "coordinates"),
          ("order-m", "coordinates"), ("initial-vector", "norm-error"), ("coordinates", "norm-error"),
          ("initial-vector", "return-step"), ("permutation", "return-step"),
          ("phase-indices", "return-step"), ("order-m", "return-step"))),
        ("ffss-concentration", "concentration_particles_sim", ("solute", "solvent", "solution"), (("solute", "solution"), ("solvent", "solution"))),
        ("ffss-breakdown", "dielectric_breakdown_sim", ("anode", "gap", "cathode"), (("anode", "gap"), ("gap", "cathode"))),
        ("ffss-doppler", "doppler_shift_sim", ("source", "wavefront", "observer"), (("source", "wavefront"), ("wavefront", "observer"))),
        ("ffss-double-slit", "double_slit_sim", ("source", "slit-a", "slit-b", "screen"), (("source", "slit-a"), ("source", "slit-b"), ("slit-a", "screen"), ("slit-b", "screen"))),
        ("ffss-einstein", "einstein_predictions_sim", ("clock", "observer", "horizon", "shadow"), (("clock", "observer"), ("horizon", "shadow"))),
        ("ffss-epicycle", "epicycle_fourier_sim", ("deferent", "epicycle", "mars"), (("deferent", "epicycle"), ("epicycle", "mars"))),
        ("ffss-etch", "etch_sketch_sim", ("dial-x", "stylus", "dial-y"), _both((("dial-x", "stylus"), ("dial-y", "stylus")))),
        ("ffss-em-induction-panels", "em_induction_panels_sim", ("generator", "load", "secondary"), (("generator", "load"), ("load", "secondary"))),
        ("ffss-faraday", "faraday_induction_sim", ("magnet", "coil", "current"), (("magnet", "coil"), ("coil", "current"))),
        ("ffss-fermat", "fermat_refraction_sim", ("source", "interface", "observer"), (("source", "interface"), ("interface", "observer"))),
        ("ffss-wave-return", "five_magic_experiments_sim", ("outward", "jolt", "refocus"), (("outward", "jolt"), ("jolt", "refocus"))),
        ("ffss-salt-crystal", "five_magic_experiments_sim", ("brine", "crystal", "cube"), (("brine", "crystal"), ("crystal", "cube"))),
        ("ffss-tear", "five_magic_experiments_sim", ("tool", "crack"), (("tool", "crack"),)),
        ("ffss-snap", "five_magic_experiments_sim", ("relaxing", "released"), (("relaxing", "released"),)),
        ("ffss-fourier-square", "fourier_square_sim", ("mode-1", "mode-3", "square"), (("mode-1", "square"), ("mode-3", "square"))),
        ("ffss-fresnel", "fresnel_diffraction_sim", fresnel[0], fresnel[1]),
        ("ffss-gamma", "gamma_quadrature_sim", ("integrand", "panels", "value"), (("integrand", "panels"), ("panels", "value"))),
        ("ffss-golden-spiral", "golden_spiral_sim", ("seed", "turn", "radius"), (("seed", "turn"), ("turn", "radius"))),
        ("ffss-gorkov", "gorkov_acoustic_trap_sim", ("wave", "trap", "particle"), (("wave", "trap"), ("trap", "particle"))),
        ("ffss-harmonic", "harmonic_addition_sim", ("tone-a", "tone-b", "sum"), (("tone-a", "sum"), ("tone-b", "sum"))),
        ("ffss-hydrogen", "hydrogen_orbital_sim", ("nucleus", "orbital"), (("nucleus", "orbital"),)),
        ("ffss-jacobian-fold", "jacobian_fold_sim", ("square", "fold", "envelope"), (("square", "fold"), ("fold", "envelope"))),
        ("ffss-jacobian", "jacobian_hessian_sim", ("start", "iterate", "minimum"), (("start", "iterate"), ("iterate", "minimum"))),
        ("ffss-linear-transform-3d", "linear_transform_3d_sim", ("mesh", "matrix", "image"), (("mesh", "matrix"), ("matrix", "image"))),
        ("ffss-math-trees", "math_trees_sim", ("lattice", "rule", "pattern"), (("lattice", "rule"), ("rule", "pattern"))),
        ("ffss-klein-gordon", "klein_gordon_packet_sim", ("packet", "medium"), _both((("packet", "medium"),))),
        # MagSafe's coupled x/y/angle potential, damping and dissipated-energy state.
        ("ffss-central-force", "central_force_sim", ("x", "y", "vx", "vy"), _both((("x", "vx"), ("y", "vy"), ("x", "vy"), ("y", "vx")))),
        # Central-force error comparison: integrated orbit and exact
        # r(theta) sampled against each other, error as the output.
        ("ffss-central-force-error", "central_force_error_sim", ("orbit", "exact", "error"),
         (("orbit", "error"), ("exact", "error"))),
        # Central-force exponent sweep: one initial condition run at a
        # ladder of exponents, outcome and radius range as the output.
        ("ffss-central-force-exponent-sweep", "central_force_exponent_sweep_sim",
         ("exponent", "orbit", "outcome"),
         (("exponent", "orbit"), ("orbit", "outcome"))),
        # Dome ring stacking: laid courses load the thrust line; the open
        # top ring's hoop thrust and joint friction gate each stage.
        ("ffss-dome-ring-stack", "dome_ring_stack_sim", ("courses", "thrust-line", "hoop", "friction"),
         (("courses", "thrust-line"), ("hoop", "thrust-line"), ("thrust-line", "friction"))),
        # Dome error comparison: discrete course weights and hoop sign
        # sampled against the membrane closed form, error as the output.
        ("ffss-dome-membrane-error", "dome_membrane_error_sim", ("courses", "membrane", "error"),
         (("courses", "error"), ("membrane", "error"))),
        # Dome support comparison: herringbone friction and chain
        # capacity gate the same stacking physics four ways.
        ("ffss-dome-support-comparison", "dome_support_comparison_sim",
         ("courses", "herringbone", "chain", "thrust-line"),
         (("herringbone", "courses"), ("courses", "thrust-line"),
          ("chain", "thrust-line"))),
        # Play impulse: a capped strike drives the hanging target's
        # damped swing; weak contacts never register (github.io #1175).
        ("ffss-play-impulse", "play_impulse_sim", ("impulse", "swing", "score"),
         (("impulse", "swing"), ("swing", "score"))),
        ("ffss-magsafe-snap", "magsafe_sim", ("x", "y", "vx", "vy", "theta", "omega", "w_damp"),
         (("vx", "x"), ("vy", "y"), ("omega", "theta"),
          ("x", "vx"), ("y", "vx"), ("theta", "vx"), ("vx", "vx"),
          ("x", "vy"), ("y", "vy"), ("theta", "vy"), ("vy", "vy"),
          ("x", "omega"), ("y", "omega"), ("theta", "omega"), ("omega", "omega"),
          ("vx", "w_damp"), ("vy", "w_damp"), ("omega", "w_damp"))),
        # MagSafe gap cycle: the driven gap and its history state
        # decide capture/release; attenuation follows the gap.
        ("ffss-magsafe-gap-cycle", "magsafe_gap_cycle_sim",
         ("gap", "snapped", "attenuation"),
         (("gap", "snapped"), ("snapped", "gap"), ("gap", "attenuation"))),
        ("ffss-maxwell", "maxwell_vacuum_wave_sim", maxwell[0], maxwell[1]),
        ("ffss-auxetic", "negative_poisson_sim", ("lattice", "load"), _both((("lattice", "load"),))),
        ("ffss-pickup", "pickup_bed_drag_sim", ("bed", "wake", "tailgate"), (("bed", "wake"), ("wake", "tailgate"))),
        ("ffss-radar", "radar_echo_sim", ("transmitter", "target", "echo"), (("transmitter", "target"), ("target", "echo"))),
        ("ffss-residue", "residue_theorem_sim", ("contour", "pole"), (("contour", "pole"),)),
        # Queue overflow: frame load spills past capacity into adjacent
        # cells; reaching the control cell makes input read as control.
        ("ffss-queue-overflow", "queue_overflow_sim", ("frame-load", "queue", "adjacent-cells", "control-cell"),
         (("frame-load", "queue"), ("queue", "adjacent-cells"), ("adjacent-cells", "control-cell"))),
        ("ffss-rigid-body", "rigid_body_6dof_sim", ("body", "force", "torque"), (("force", "body"), ("torque", "body"))),
        ("ffss-schrodinger", "schrodinger_packet_sim", schrodinger[0], schrodinger[1]),
        ("ffss-shoulder-motion", "shoulder_motion_sim", ("humerus", "scapula", "muscles"), (("muscles", "humerus"), ("humerus", "scapula"))),
        ("ffss-single-slit", "single_slit_sim", ("source", "slit", "screen"), (("source", "slit"), ("slit", "screen"))),
        ("ffss-sphere-area", "sphere_area_element_sim", ("pole", "patch", "sphere"), (("pole", "patch"), ("patch", "sphere"))),
        ("ffss-swing-pump", "swing_pump_sim", ("handle", "pump", "tank"), (("handle", "pump"), ("pump", "tank"))),
        ("ffss-symbolic-wave", "symbolic_syntax_sim", ("wavelength", "wave-number", "phase"), (("wavelength", "wave-number"), ("wave-number", "phase"))),
        ("ffss-higgs", "symbolic_syntax_sim", ("minus-vev", "origin", "plus-vev"), (("minus-vev", "origin"), ("origin", "plus-vev"))),
        ("ffss-taut-string", "taut_string_sim", ("left", "ball", "right"), _both((("left", "ball"), ("ball", "right")))),
        ("ffss-tetris", "tetris_board_sim", ("board", "piece"), (("piece", "board"),)),
        ("ffss-unit-circle", "unit_circle_projection_sim", ("angle", "cosine", "sine"), (("angle", "cosine"), ("angle", "sine"))),
        ("ffss-van-der-waals", "van_der_waals_sim", ("piston", "gas"), _both((("piston", "gas"),))),
        ("ffss-vicsek", "vicsek_flocking_sim", ("particle", "neighbors"), _both((("particle", "neighbors"),))),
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
        ("ffss-observatory-shaft", "observatory_sim", ("adit", "shaft", "landing"), (("adit", "shaft"), ("shaft", "landing"))),
        ("ffss-observatory-chute", "observatory_sim", ("debris", "pitch", "friction"), (("debris", "pitch"), ("pitch", "friction"))),
        ("ffss-observatory-bolt", "observatory_sim", ("loose", "bolt", "rock"), (("loose", "bolt"), ("bolt", "rock"))),
        ("ffss-observatory-lightning", "observatory_sim", ("rod", "copper", "plate"), (("rod", "copper"), ("copper", "plate"))),
        ("ffss-observatory-pillar", "observatory_sim", ("span", "pillar"), (("pillar", "span"),)),
        ("ffss-rocket-build-mass", "rocket_build_sim", ("propellant", "oxygen", "structure"), (("propellant", "structure"), ("oxygen", "structure"))),
        ("ffss-rocket-build-stage", "rocket_build_sim", ("lower", "upper"), (("lower", "upper"),)),
        ("ffss-rocket-build-orbit", "rocket_build_sim", ("exhaust", "orbit-speed"), (("exhaust", "orbit-speed"),)),
        ("ffss-three-box", "three_box_sim", ("a", "b", "c"), (("a", "b"), ("b", "a"), ("b", "c"))),
        ("ffss-heat-plate", "heat_plate_sim", ("cell", "neighbours", "edge"), (("cell", "neighbours"), ("neighbours", "cell"), ("neighbours", "edge"))),
        ("ffss-three-body", "three_body_sim", ("star-1", "star-2", "star-3"), _both((("star-1", "star-2"), ("star-2", "star-3"), ("star-1", "star-3")))),
        ("ffss-brownian", "brownian_particles_sim", ("kick", "particle", "msd"), (("kick", "particle"), ("particle", "msd"))),
        ("ffss-forest-fire", "forest_fire_sim", ("bare", "tree", "fire"), (("bare", "tree"), ("tree", "fire"), ("fire", "bare"))),
        ("ffss-beat", "beat_tone_sim", ("tone-a", "tone-b", "envelope"), (("tone-a", "envelope"), ("tone-b", "envelope"))),
        ("ffss-periodic-shell", "periodic_shell_sim",
         ("atomic-number", "madelung-slots", "microstate", "occupied", "pauli-violations",
          "subshell-counts", "block-counts", "unpaired-electrons", "period", "noble-closures", "block-transitions"),
         (("atomic-number", "microstate"), ("madelung-slots", "microstate"),
          ("microstate", "occupied"), ("occupied", "pauli-violations"), ("microstate", "pauli-violations"),
          ("microstate", "subshell-counts"), ("microstate", "block-counts"),
          ("subshell-counts", "unpaired-electrons"), ("subshell-counts", "period"),
          ("atomic-number", "noble-closures"), ("atomic-number", "block-transitions"),
          ("microstate", "block-transitions"))),
        ("ffss-symmetry-walk", "symmetry_walk_sim",
         ("degree", "generators", "permutations", "transition-table", "lazy-prob", "probabilities",
          "parity-mask", "uniform", "even-mass", "odd-mass", "total-variation", "entropy", "support"),
         (("degree", "generators"), ("degree", "permutations"),
          ("generators", "transition-table"), ("permutations", "transition-table"),
          ("lazy-prob", "probabilities"), ("transition-table", "probabilities"),
          ("probabilities", "probabilities"), ("permutations", "parity-mask"), ("permutations", "uniform"),
          ("probabilities", "even-mass"), ("parity-mask", "even-mass"),
          ("probabilities", "odd-mass"), ("parity-mask", "odd-mass"),
          ("probabilities", "total-variation"), ("uniform", "total-variation"),
          ("probabilities", "entropy"), ("permutations", "support"), ("probabilities", "support"))),
        ("ffss-spinor-cyclic-orbit", "spinor_gate_sim",
         ("order-n", "cycles", "axis", "initial-spinor", "spinor-state", "bloch-vector", "overlap", "norm-error"),
         (("order-n", "spinor-state"), ("cycles", "spinor-state"), ("axis", "spinor-state"),
          ("initial-spinor", "spinor-state"), ("spinor-state", "spinor-state"),
          ("spinor-state", "bloch-vector"), ("spinor-state", "overlap"),
          ("initial-spinor", "overlap"), ("spinor-state", "norm-error"))),
        ("ffss-weyl-holonomy-loop", "weyl_phase_space_sim",
         ("dimension", "shift-a", "clock-b", "initial-state", "amplitudes", "norm-error", "holonomy-phase"),
         (("dimension", "amplitudes"), ("shift-a", "amplitudes"), ("clock-b", "amplitudes"),
          ("initial-state", "amplitudes"), ("amplitudes", "amplitudes"),
          ("amplitudes", "norm-error"), ("initial-state", "holonomy-phase"),
          ("amplitudes", "holonomy-phase"))),
        ("ffss-qudit-harper-walk", "weyl_phase_space_sim",
         ("dimension", "coupling-rate", "initial-site", "time", "amplitudes", "probabilities", "energy", "norm-error"),
         (("dimension", "amplitudes"), ("coupling-rate", "amplitudes"), ("initial-site", "amplitudes"),
          ("time", "amplitudes"), ("amplitudes", "amplitudes"),
          ("amplitudes", "probabilities"), ("probabilities", "norm-error"),
          ("amplitudes", "energy"), ("coupling-rate", "energy"))),
        ("ffss-lattice-2d-walk", "lattice_wavepacket_sim",
         ("lattice", "size", "hopping-rate", "time", "amplitudes", "return-probability", "msd",
          "energy", "norm-error", "symmetry-error"),
         (("lattice", "amplitudes"), ("size", "amplitudes"), ("hopping-rate", "amplitudes"),
          ("time", "amplitudes"), ("amplitudes", "amplitudes"),
          ("amplitudes", "return-probability"), ("amplitudes", "msd"),
          ("amplitudes", "energy"), ("hopping-rate", "energy"),
          ("amplitudes", "norm-error"), ("amplitudes", "symmetry-error"))),
        ("ffss-polyhedral-cayley-walk", "polyhedral_walk_sim",
         ("group", "lazy-prob", "generators", "probabilities", "total-variation", "entropy", "prob-sum-error"),
         (("group", "generators"), ("group", "probabilities"), ("generators", "probabilities"),
          ("lazy-prob", "probabilities"), ("probabilities", "probabilities"),
          ("probabilities", "total-variation"), ("probabilities", "entropy"),
          ("probabilities", "prob-sum-error"))),
        ("ffss-polyhedral-spinor-orbit", "polyhedral_walk_sim",
         ("group", "axis-order", "spinor-state", "bloch-vector", "overlap", "norm-error"),
         (("group", "spinor-state"), ("axis-order", "spinor-state"),
          ("spinor-state", "spinor-state"), ("spinor-state", "bloch-vector"),
          ("spinor-state", "overlap"), ("spinor-state", "norm-error"))),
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
