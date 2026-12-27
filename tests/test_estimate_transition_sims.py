"""📈 The models the portfolio's 推定・推移工房 runs, each against a solution or count obtained another way."""

import cmath
import math
import random
import unittest

from fluidlib.beat_tone_sim import simulate_beat_tone
from fluidlib.brownian_particles_sim import simulate_brownian_particles
from fluidlib.domain_queues import simulate_domain_flow
from fluidlib.forest_fire_sim import simulate_forest_fire
from fluidlib.heat_plate_sim import simulate_heat_plate
from fluidlib.three_body_sim import SOFTENING, simulate_three_body
from fluidlib.three_box_sim import simulate_three_box


class EstimateTransitionTests(unittest.TestCase):
    def test_three_boxes_follow_the_eigenvalue_solution(self):
        """A and B from the two roots of r^2 + (ab + ba + bc) r + ab bc = 0, at rates A x 10^-N drawn at random."""
        rng = random.Random(20261227)
        for _ in range(20):
            ab, ba, bc = (rng.uniform(1, 10) * 10 ** -rng.randint(1, 3) for _ in range(3))
            a0, b0, t = rng.uniform(1, 200), rng.uniform(0, 50), rng.uniform(1, 40)
            run = simulate_three_box(t, 4000, a0=a0, b0=b0, k_ab=ab, k_ba=ba, k_bc=bc, sample_count=5)
            s, p = ab + ba + bc, ab * bc
            root = cmath.sqrt(s * s - 4 * p)
            r1, r2 = (-s + root) / 2, (-s - root) / 2
            slope = -ab * a0 + ba * b0
            for row in run["samples"]:
                e1, e2 = cmath.exp(r1 * row["t"]), cmath.exp(r2 * row["t"])
                a = ((slope - r2 * a0) * e1 - (slope - r1 * a0) * e2) / (r1 - r2)
                da = ((slope - r2 * a0) * r1 * e1 - (slope - r1 * a0) * r2 * e2) / (r1 - r2)
                self.assertAlmostEqual(row["a"], a.real, delta=1e-6, msg=str((ab, ba, bc)))
                expected_b = ((da + ab * a) / ba).real
                self.assertAlmostEqual(row["b"], expected_b, delta=max(1e-5, 1e-5 * abs(expected_b)), msg=str((ab, ba, bc)))
            assert run["max_total_error"] < 1e-9
        with self.assertRaisesRegex(ValueError, "too long"):
            simulate_three_box(10, 5, k_ab=2)

    def test_the_plates_slowest_mode_decays_as_the_heat_equation_says(self):
        run = simulate_heat_plate(60, cells=40, side_cm=20, diffusivity_cm2_per_s=1.1, hot_c=80, initial="mode", sample_count=7)
        rate = 2 * math.pi ** 2 * 1.1 / 20 ** 2
        for row in run["samples"]:
            expected = 100 * math.exp(-rate * row["time_s"])
            self.assertAlmostEqual(row["kept_percent"], expected, delta=max(1e-12, 0.01 * abs(expected)))
        spot = simulate_heat_plate(30, cells=16, sample_count=4)
        assert spot["samples"][0]["peak_c"] == 100 and spot["ratio"] <= 0.25
        for frame in spot["frames"]:   # the same from every side, never below the edge or above the start
            assert frame == [row[::-1] for row in frame] == frame[::-1] == [list(column) for column in zip(*frame)]
            assert 0 <= min(map(min, frame)) and max(map(max, frame)) <= 100
        kept = [row["kept_percent"] for row in spot["samples"]]
        assert kept == sorted(kept, reverse=True)

    def test_three_stars_turn_as_one_rigid_triangle_and_keep_their_energy(self):
        for mass3 in (0.5, 1.0, 2.5):
            run = simulate_three_body(3.0, 6000, mass3=mass3, tilt_deg=0, sample_count=7)
            expected_omega = math.sqrt((2 + mass3) / (1 + SOFTENING ** 2) ** 1.5)
            self.assertAlmostEqual(run["omega"], expected_omega, delta=max(1e-12, 1e-6 * abs(expected_omega)))
            first = run["samples"][0]
            for row in run["samples"]:
                turn = run["omega"] * row["t"]
                self.assertAlmostEqual(row["closest"], 1, delta=1e-4)
                for i in "123":
                    x, y = first["x" + i], first["y" + i]
                    self.assertAlmostEqual(row["x" + i], x * math.cos(turn) - y * math.sin(turn), delta=1e-3)
                    self.assertAlmostEqual(row["y" + i], x * math.sin(turn) + y * math.cos(turn), delta=1e-3)
            assert run["relative_energy_error_percent"] < 1e-3
        coarse, fine = (simulate_three_body(4.0, steps)["max_energy_error"] for steps in (2000, 4000))
        assert fine < coarse / 3   # leapfrog: second order

    def test_the_diffusion_coefficient_is_estimated_back_from_the_tracks(self):
        for d in (0.05, 1.0, 7.5):
            run = simulate_brownian_particles(4.0, 40, particles=4000, d_um2_per_s=d, seed=int(d * 1000))
            self.assertAlmostEqual(run["estimated_d"], d, delta=max(1e-12, 0.12 * abs(d)))
            self.assertAlmostEqual(run["samples"][-1]["theory_um2"], 16 * d, delta=max(1e-12, 1e-6 * abs(16 * d)))
        assert simulate_brownian_particles(seed=3) == simulate_brownian_particles(seed=3)

    def test_the_forest_burns_by_its_rules(self):
        run = simulate_forest_fire(30, cells=24, density=0.8, grow=0.05, lightning=0.002, seed=5)
        n = 24
        for before, after in zip(run["frames"], run["frames"][1:]):
            for i in range(n):
                for j in range(n):
                    near = [before[a][b] for a, b in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)) if 0 <= a < n and 0 <= b < n]
                    if before[i][j] == 2:
                        assert after[i][j] == 0
                    elif before[i][j] == 1:
                        assert after[i][j] in ((2,) if 2 in near else (1, 2))
                    else:
                        assert after[i][j] in (0, 1)
        for row in run["samples"]:
            self.assertAlmostEqual(row["trees_percent"] + row["fires_percent"] + row["bare_percent"], 100, delta=1e-4)
        # No growth and no lightning: a full forest burns out as one diamond, a ring further each step.
        still = simulate_forest_fire(5, cells=24, density=1, grow=0, lightning=0)
        assert [round(row["fires_percent"] * n * n / 100) for row in still["samples"]] == [1, 4, 8, 12, 16, 20]

    def test_the_beat_is_counted_in_the_sound_itself(self):
        for f1, f2 in ((440, 444), (300, 307), (500, 490)):
            run = simulate_beat_tone(1.0, 4000, f1_hz=f1, f2_hz=f2)
            assert run["beat_hz"] == abs(f1 - f2)
            self.assertAlmostEqual(abs(f1 - f2), run["counted_hz"], delta=max(1e-12, 0.05 * abs(run["counted_hz"])))
            assert all(abs(row["sum"]) <= row["envelope"] + 1e-9 for row in run["samples"])
        assert simulate_beat_tone(0.5, f1_hz=440, f2_hz=440)["counted_hz"] is None
        with self.assertRaisesRegex(ValueError, "samples per cycle"):
            simulate_beat_tone(2.0, 4000, f1_hz=2000)

    def test_a_recorded_queue_balances_at_every_step(self):
        run = simulate_domain_flow("network", inflow_per_step=9, capacity_per_step=4, buffer_limit=20, steps=12, record=True)
        assert len(run["samples"]) == 13 and run["dropped"] > 0
        assert all(row["total_in"] == row["processed"] + row["queued"] + row["dropped"] for row in run["samples"])
        assert {key: run["samples"][-1][key] for key in ("total_in", "processed", "queued", "dropped")} == {
            key: run[key] for key in ("total_in", "processed", "queued", "dropped")}
        assert "samples" not in simulate_domain_flow("traffic")
