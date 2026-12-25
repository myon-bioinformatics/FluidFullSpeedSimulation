"""Acceptance and still-projection checks for the centrality spine model."""

from __future__ import annotations

import unittest

from fluidlib.centrality_spine_guide import LESSON_STEPS, compare, lesson_records, numeric_frames
from fluidlib.centrality_spine_sim import simulate_centrality_spine
from scripts.centrality_spine import DOC, observations, report


class CentralitySpineSimTests(unittest.TestCase):
    def test_path_uses_model_edges_and_spine_is_not_an_edge(self) -> None:
        result = simulate_centrality_spine()
        self.assertEqual(result["schema"], "centrality-spine/v1")
        self.assertEqual(result["graphs"], 177)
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
                "ffss-piston", "ffss-dielectric-slab", "ffss-eddy-brake", "ffss-joint",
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
