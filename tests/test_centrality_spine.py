"""Acceptance and still-projection checks for the centrality spine model."""

from __future__ import annotations

import unittest

from fluidlib.centrality_spine_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.centrality_spine_sim import cases, simulate_centrality_spine
from fluidlib.charged_particle_em_sim import simulate_charged_particle_em
from fluidlib.lagrangian_disk_bowl_sim import simulate_lagrangian_disk_bowl
from scripts.centrality_spine import DOC, observations, report

# Directed state-equation edges recorded after PR #301, locked so a reversed
# coupling such as vy -> vz or xd -> pd cannot pass as an undirected pair.
STATE_EQUATION_EDGES = {
    "ffss-logistic": (("population", "population"),),
    "ffss-bounce": (("height", "velocity"), ("velocity", "height")),
    "ffss-pendulum": (("theta", "omega"), ("omega", "theta")),
    "ffss-van-der-pol": (("v", "x"), ("x", "v"), ("v", "v")),
    "ffss-driven-oscillator": (("v", "x"), ("x", "v"), ("v", "v"), ("t", "v")),
    "ffss-cart-pendulum": (("vx", "x"), ("theta", "vx"), ("omega", "vx"), ("omega", "theta"), ("theta", "omega"), ("omega", "omega")),
    "ffss-charged-particle": (("vx", "x"), ("vy", "y"), ("vy", "vx"), ("vx", "vy"), ("vy", "e_work")),
    "ffss-coriolis": (("vx", "x"), ("vy", "y"), ("vy", "vx"), ("vx", "vy")),
    "ffss-kepler": (("vx", "x"), ("vy", "y"), ("x", "vx"), ("y", "vx"), ("x", "vy"), ("y", "vy")),
    "ffss-rocket": (("velocity", "height"), ("t", "velocity"), ("mass", "velocity"), ("t", "mass")),
    "ffss-projectile": (("vx", "x"), ("vy", "y"), ("vx", "vx"), ("vy", "vy")),
    "ffss-spin": (("mx", "my"), ("my", "mx"), ("my", "mz"), ("mz", "my"), ("mz", "mx"), ("mx", "mz")),
    "ffss-foucault": (("vx", "x"), ("vy", "y"), ("x", "vx"), ("vy", "vx"), ("y", "vy"), ("vx", "vy")),
    "ffss-geostrophic": (("u", "v"), ("v", "u")),
    "ffss-atmosphere": (("altitude", "pressure"), ("pressure", "pressure"), ("altitude", "column"), ("pressure", "column")),
    "ffss-hall": (("hall", "hall"),),
    "ffss-hawk-dove": (("hawk", "dove"), ("dove", "hawk"), ("hawk", "hawk")),
    "ffss-isostatic": (("depression", "uplift"), ("uplift", "depression"), ("depression", "depression")),
    "ffss-centrifuge": (("radius", "radius"),),
    "ffss-osmosis": (("height", "height"),),
    "ffss-stokes": (("velocity", "distance"), ("velocity", "velocity")),
    "ffss-rotor-drag": (("omega", "omega"),),
    "ffss-torsion": (("omega", "theta"), ("theta", "omega"), ("omega", "omega")),
    "ffss-plasma": (("x", "v"), ("v", "x")),
    "ffss-mirror": (("z", "vz"), ("vz", "z")),
    "ffss-dielectric-slab": (("x", "v"), ("v", "x")),
    "ffss-eddy-brake": (("v", "x"), ("x", "v"), ("v", "v")),
    "ffss-joint": (("speed", "angle"), ("angle", "speed"), ("speed", "speed")),
    "ffss-photoelectric": (("v", "x"),),
    "ffss-rolling": (("speed", "distance"), ("speed", "spin")),
    "ffss-rutherford": (("vx", "x"), ("vy", "y"), ("x", "vx"), ("y", "vx"), ("x", "vy"), ("y", "vy")),
    "ffss-tennis": (("w1", "w2"), ("w2", "w1"), ("w2", "w3"), ("w3", "w2"), ("w3", "w1"), ("w1", "w3")),
    "ffss-elastic-wall": (("v-small", "x-small"), ("v-big", "x-big"), ("x-small", "x-big"), ("x-big", "x-small"), ("v-small", "v-big"), ("v-big", "v-small")),
    "ffss-afir": (("x", "x"),),
    "ffss-disk-bowl": (("xd", "x"), ("pd", "phi"), ("x", "xd"), ("phi", "xd"), ("pd", "xd"), ("x", "pd"), ("phi", "pd"), ("pd", "pd")),
    "ffss-adiabatic-piston": (("x", "v"), ("v", "x")),
}


class CentralitySpineSimTests(unittest.TestCase):
    def test_path_uses_model_edges_and_spine_is_not_an_edge(self) -> None:
        result = simulate_centrality_spine()
        self.assertEqual(result["schema"], "centrality-spine/v1")
        self.assertEqual(result["graphs"], 176)
        self.assertTrue(result["path_ok"])
        self.assertTrue(result["accepted"])
        self.assertEqual(
            [row["name"] for row in result["cases"]],
            [
                "bridge", "ffss-money", "ffss-gold", "ffss-rare-metal", "ffss-circulation",
                "ffss-still", "ffss-thermal-coal", "ffss-thermal-lng", "ffss-metal",
                "ffss-steam", "ffss-r32", "ffss-house", "ffss-heat-pump", "ffss-csf",
                "ffss-outlets", "ffss-moniac", "ffss-cask", "ffss-still-cuts",
                "ffss-still-bonne", "ffss-shishi", "ffss-cup", "ffss-utube",
                "ffss-bottle", "ffss-organ", "ffss-somen", "ffss-bamboo", "ffss-drape",
                "ffss-steam-lng", "ffss-clock", "ffss-rain", "ffss-csf-blocked",
                "ffss-cask-soak", "ffss-csf-paired",
                "ffss-dam", "ffss-rna-turnover", "ffss-rna-competition",
                "ffss-coupling-filled", "ffss-coupling-locked", "ffss-coupling-empty",
                "ffss-daniell-none", "ffss-daniell-porous", "ffss-daniell-wall",
                "ffss-atom", "ffss-sir", "ffss-rc2", "ffss-traffic", "ffss-packet",
                "ffss-supply", "ffss-settlement",
                "ffss-speed", "ffss-flume", "ffss-flume-hopper", "ffss-clock-shapes",
                "ffss-bernoulli", "ffss-gripper",
                "ffss-willans-coal", "ffss-willans-lng", "ffss-predator", "ffss-compete",
                "ffss-toggle", "ffss-pk", "ffss-bateman", "ffss-consecutive", "ffss-reversible",
                "ffss-thermal2", "ffss-gene", "ffss-nephron", "ffss-chemostat", "ffss-brusselator",
                "ffss-facilitated", "ffss-henry", "ffss-donnan", "ffss-immune",
                "ffss-wheatstone-bridge",
                "ffss-fill", "ffss-drain", "ffss-orifice", "ffss-delay", "ffss-weir", "ffss-valve",
                "ffss-loop", "ffss-hammer", "ffss-energy-coal", "ffss-energy-lng", "ffss-blood-links",
                "ffss-heat", "ffss-acoustic", "ffss-shallow", "ffss-poiseuille", "ffss-string",
                "ffss-link-chain", "ffss-cockcroft", "ffss-lead", "ffss-neutron", "ffss-gait",
                "ffss-governor", "ffss-rack", "ffss-treadle", "ffss-balance", "ffss-five-bar",
                "ffss-pendulum2", "ffss-rail", "ffss-mm", "ffss-hill", "ffss-substrate-inhibition",
                "ffss-competitive", "ffss-second-order", "ffss-autocatalytic", "ffss-weak-acid",
                "ffss-nernst", "ffss-cytokine", "ffss-nephron-urea", "ffss-langmuir", "ffss-harvest",
                "ffss-mutual", "ffss-coupled", "ffss-spring2", "ffss-rlc", "ffss-rl", "ffss-lorenz",
                "ffss-fitzhugh", "ffss-hemoglobin", "ffss-rabi", "ffss-vacuum", "ffss-joule",
                "ffss-radiative", "ffss-planet",                 "ffss-runaway", "ffss-titration",
                "ffss-oldham", "ffss-hoeken", "ffss-cardan", "ffss-scissor",
                "ffss-allele", "ffss-belt", "ffss-typewriter", "ffss-lif",
                "ffss-chain", "ffss-rectifier", "ffss-lattice",
                "ffss-logistic", "ffss-bounce", "ffss-pendulum", "ffss-van-der-pol",
                "ffss-driven-oscillator", "ffss-cart-pendulum", "ffss-charged-particle",
                "ffss-coriolis", "ffss-kepler", "ffss-rocket", "ffss-projectile", "ffss-spin",
                "ffss-foucault", "ffss-geostrophic", "ffss-atmosphere", "ffss-hall",
                "ffss-hawk-dove", "ffss-isostatic", "ffss-centrifuge", "ffss-osmosis",
                "ffss-stokes", "ffss-rotor-drag", "ffss-torsion", "ffss-plasma", "ffss-mirror",
                "ffss-dielectric-slab", "ffss-eddy-brake", "ffss-joint",
                "ffss-photoelectric", "ffss-rolling", "ffss-rutherford", "ffss-tennis",
                "ffss-elastic-wall", "ffss-afir", "ffss-disk-bowl", "ffss-adiabatic-piston",
            ],
        )
        outlets = next(row for row in result["cases"] if row["name"] == "ffss-outlets")
        self.assertEqual(outlets["path"], [])
        self.assertEqual(result["cases"][-1]["path"], ["v", "x"])
        empty = next(row for row in result["cases"] if row["name"] == "ffss-coupling-empty")
        self.assertEqual(empty["path"], [])
        self.assertFalse(result["animation_played"])
        self.assertEqual(simulate_centrality_spine(), result)

    def test_state_equation_directed_edges_match_odes(self) -> None:
        by_name = {case["name"]: case for case in cases()}
        self.assertNotIn("ffss-piston", by_name)
        self.assertIn("ffss-adiabatic-piston", by_name)
        names = [case["name"] for case in cases()]
        self.assertEqual(tuple(STATE_EQUATION_EDGES), tuple(names[names.index("ffss-logistic"):]))
        for name, edges in STATE_EQUATION_EDGES.items():
            self.assertEqual(by_name[name]["edges"], edges, name)

        charged = by_name["ffss-charged-particle"]
        self.assertEqual(charged["nodes"], ("x", "y", "z", "vx", "vy", "e_work"))
        self.assertEqual(
            charged["edges"],
            (("vx", "x"), ("vy", "y"), ("vy", "vx"), ("vx", "vy"), ("vy", "e_work")),
        )
        self.assertNotIn("vz", charged["nodes"])
        self.assertNotIn(("vy", "vz"), charged["edges"])
        self.assertNotIn(("vz", "z"), charged["edges"])
        self.assertEqual(charged["spine"], ("vy", "vx", "e_work", "x", "y", "z"))
        self.assertEqual(charged["path"], ("e_work", "vy", "vx", "x"))
        charged_run = simulate_charged_particle_em(duration_s=0.2, steps=40, sample_count=4, vz0_mps=0.5)
        self.assertEqual({sample["vz_mps"] for sample in charged_run["samples"]}, {0.5})
        self.assertNotEqual(charged_run["samples"][0]["z_m"], charged_run["samples"][-1]["z_m"])
        self.assertNotEqual(
            charged_run["samples"][0]["electric_work_j"],
            charged_run["samples"][-1]["electric_work_j"],
        )

        disk = by_name["ffss-disk-bowl"]
        self.assertEqual(disk["nodes"], ("x", "phi", "xd", "pd"))
        self.assertEqual(
            disk["edges"],
            (
                ("xd", "x"), ("pd", "phi"), ("x", "xd"), ("phi", "xd"),
                ("pd", "xd"), ("x", "pd"), ("phi", "pd"), ("pd", "pd"),
            ),
        )
        self.assertNotIn(("xd", "pd"), disk["edges"])
        self.assertIn(("x", "pd"), disk["edges"])
        self.assertEqual(disk["spine"], ("pd", "xd", "phi", "x"))
        self.assertEqual(disk["path"], ("phi", "pd", "x"))
        bowl = simulate_lagrangian_disk_bowl(duration_s=0.05, steps=80, sample_count=3)
        self.assertLess(bowl["max_energy_error_j"], 1e-9)

        rolling = by_name["ffss-rolling"]
        self.assertEqual(rolling["nodes"], ("distance", "speed", "spin"))
        self.assertEqual(rolling["edges"], (("speed", "distance"), ("speed", "spin")))
        wall = by_name["ffss-elastic-wall"]
        self.assertEqual(
            wall["edges"],
            (
                ("v-small", "x-small"), ("v-big", "x-big"),
                ("x-small", "x-big"), ("x-big", "x-small"),
                ("v-small", "v-big"), ("v-big", "v-small"),
            ),
        )

        directed = {tuple(edge) for edge in charged["edges"]}
        self.assertIn(("vy", "e_work"), directed)
        self.assertNotIn(("e_work", "vy"), directed)
        disk_directed = {tuple(edge) for edge in disk["edges"]}
        self.assertIn(("x", "pd"), disk_directed)
        self.assertNotIn(("pd", "x"), disk_directed)
        self.assertNotIn(("xd", "pd"), disk_directed)

    def test_still_records_and_document(self) -> None:
        result = observations()
        self.assertEqual(len(LESSON_STEPS), 4)
        self.assertTrue(lesson_records()[0]["frames"].get("guide"))
        self.assertEqual(list(numeric_frames(result)[0]), ["frames"])
        self.assertTrue(compare(result))
        source = DOC.read_text(encoding="utf-8")
        self.assertEqual(report(source, result), source)
        self.assertNotIn("gif-series", source)


if __name__ == "__main__":
    unittest.main()
