"""Behavioral checks for the shared fixed-step RK4 primitive."""

import math, unittest
from unittest.mock import patch

from fluidlib import rk4

from fluidlib.rk4 import rk4_step


class RK4StepTests(unittest.TestCase):
    def test_time_dependent_equations_in_both_directions(self):
        def rhs(t, state):
            return 2.0 * t, 3.0 * t * t

        self.assertEqual(rk4_step(rhs, 1.0, [1.0, 1.0], 0.5), (2.25, 3.375))
        self.assertEqual(rk4_step(rhs, 1.5, [2.25, 3.375], -0.5), (1.0, 1.0))

    def test_coupled_oscillator_has_fourth_order_convergence(self):
        end = 1.6
        exact = math.cos(end), -math.sin(end)
        errors = []
        for count in (4, 8, 16):
            state = (1.0, 0.0)
            for i in range(count):
                state = rk4_step(lambda t, y: (y[1], -y[0]), i * end / count, state, end / count)
            errors.append(max(abs(observed - expected) for observed, expected in zip(state, exact)))
        self.assertLess(errors[-1], 1.4e-6)
        for earlier, later in zip(errors, errors[1:]):
            self.assertGreater(earlier / later, 14.0)
            self.assertLess(earlier / later, 18.0)

    def test_stages_receive_immutable_states_without_mutating_input(self):
        initial = [-2.0, 3.0]
        calls = []

        def rhs(t, state):
            self.assertIsInstance(state, tuple)
            calls.append((t, state))
            return (0.0, 0.0)

        result = rk4_step(rhs, 2.0, initial, 1.0)
        self.assertEqual(initial, [-2.0, 3.0])
        self.assertEqual(result, (-2.0, 3.0))
        self.assertEqual([t for t, _ in calls], [2.0, 2.5, 2.5, 3.0])
        self.assertTrue(all(state == (-2.0, 3.0) for _, state in calls))

    def test_zero_step_does_not_evaluate_rhs(self):
        def forbidden(t, state):
            self.fail("a zero step must not evaluate the equations")

        initial = [2.0, -3.0]
        self.assertEqual(rk4_step(forbidden, -4.0, initial, 0.0), (2.0, -3.0))
        self.assertEqual(initial, [2.0, -3.0])
        with self.assertRaises(ValueError):
            rk4_step(forbidden, 0.0, [float("nan")], 0.0)

    def test_rejects_invalid_scalar_inputs_before_rhs(self):
        def forbidden(t, state):
            self.fail("invalid inputs must fail before equation evaluation")

        for position in ("time", "step", "state"):
            for bad in (True, "1", float("nan"), float("inf"), -float("inf"), 10**1000):
                with self.subTest(position=position, kind=type(bad).__name__), self.assertRaises(ValueError):
                    rk4_step(
                        forbidden,
                        bad if position == "time" else 0.0,
                        [bad] if position == "state" else [0.0],
                        bad if position == "step" else 1.0,
                    )
        for bad_state in ([], "1", b"1", None, 1.0):
            with self.subTest(state=bad_state), self.assertRaises(ValueError):
                rk4_step(forbidden, 0.0, bad_state, 1.0)
        with self.assertRaises(ValueError):
            rk4_step(None, 0.0, [1.0], 0.0)

    def test_rejects_wrong_dimension_and_nonfinite_derivatives_at_any_stage(self):
        for rejected_call in (1, 2, 3, 4):
            for bad in ((), (0.0,), (0.0, 0.0, 0.0), (float("nan"), 0.0), (0.0, float("inf"))):
                calls = []

                def rhs(t, state):
                    calls.append(t)
                    return bad if len(calls) == rejected_call else (0.0, 0.0)

                with self.subTest(stage=rejected_call, result=bad), self.assertRaisesRegex(
                    ValueError, f"k{rejected_call}",
                ):
                    rk4_step(rhs, 0.0, [1.0, -1.0], 1.0)
                self.assertEqual(len(calls), rejected_call)

    def test_noniterable_or_unbounded_derivative_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "2 components"):
            rk4_step(lambda t, y: 1.0, 0.0, [0.0, 0.0], 1.0)

        yielded = []

        def endless(t, y):
            while True:
                yielded.append(1)
                yield 0.0

        with self.assertRaisesRegex(ValueError, "2 components"):
            rk4_step(endless, 0.0, [0.0, 0.0], 1.0)
        self.assertEqual(len(yielded), 3)

    def test_overflowed_intermediate_state_time_and_result_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "k2 state"):
            rk4_step(lambda t, y: [1e308], 0.0, [1e308], 4.0)
        with self.assertRaisesRegex(ValueError, "k2 time"):
            rk4_step(lambda t, y: [0.0], 1.6e308, [0.0], 4e307)
        with self.assertRaisesRegex(ValueError, "RK4 result"):
            rk4_step(lambda t, y: [1e308], 0.0, [0.0], 1.0)


    def test_only_redundant_validation_is_removed(self):
        for width in (1, 2, 17):
            for dt in (0.25, -0.25, 0.0, -0.0):
                with self.subTest(width=width, dt=dt), \
                        patch.object(rk4, "_number", wraps=rk4._number) as scalar, \
                        patch.object(rk4, "_numbers", wraps=rk4._numbers) as vector:
                    calls = []
                    def rhs(t, y):
                        calls.append((t, y))
                        return (0.0,) * width
                    self.assertEqual(rk4_step(rhs, 0.125, (1.0,) * width, dt), (1.0,) * width)
                    labels = [call.args[1] for call in scalar.call_args_list]
                    vectors = [call.args[1] for call in vector.call_args_list]
                    self.assertEqual(labels, ["RK4 time", "RK4 time step"]
                                     + (["k2 time", "k4 time"] if dt else []))
                    self.assertEqual(vectors, ["RK4 state"] + (
                        ["k1 derivative", "k2 state", "k2 derivative", "k3 state",
                         "k3 derivative", "k4 state", "k4 derivative", "RK4 result"] if dt else []))
                    self.assertEqual(len(calls), 4 if dt else 0)

    def test_stage_and_result_bits_match_pre_optimization(self):
        # Recorded from FFSS main 42bbbc2, not a second implementation of RK4.
        for t, dt, stages, result in (
            (0.3, 0.17, (
                ("0x1.3333333333333p-2", "-0x0.0p+0", "0x1.3333333333333p+0"),
                ("0x1.8a3d70a3d70a4p-2", "0x1.051eb851eb852p-3", "0x1.2cac083126e97p+0"),
                ("0x1.8a3d70a3d70a4p-2", "0x1.0f7a4e7ab7564p-3", "0x1.2d98c7e28240bp+0"),
                ("0x1.e147ae147ae14p-2", "0x1.101b4bb5e0f80p-2", "0x1.2836b5335313ap+0"),
            ), ("0x1.0fec04c21d884p-2", "0x1.282510ead08a9p+0")),
            (0.3, -0.17, (
                ("0x1.3333333333333p-2", "-0x0.0p+0", "0x1.3333333333333p+0"),
                ("0x1.b851eb851eb84p-3", "-0x1.051eb851eb852p-3", "0x1.39ba5e353f7cfp+0"),
                ("0x1.b851eb851eb84p-3", "-0x1.f58644523f681p-4", "0x1.3aa71de69ad43p+0"),
                ("0x1.0a3d70a3d70a3p-3", "-0x1.f6c83ec892ab8p-3", "0x1.41e2aff880afcp+0"),
            ), ("-0x1.f65025b68cb35p-3", "0x1.41f69c1ba9ff9p+0")),
            (-0.0, math.ulp(0.0), (
                ("-0x0.0p+0", "-0x0.0p+0", "0x1.3333333333333p+0"),
                ("0x0.0p+0", "0x0.0p+0", "0x1.3333333333333p+0"),
                ("0x0.0p+0", "0x0.0p+0", "0x1.3333333333333p+0"),
                ("0x0.0000000000001p-1022", "0x0.0000000000001p-1022", "0x1.3333333333333p+0"),
            ), ("0x0.0p+0", "0x1.3333333333333p+0")),
        ):
            with self.subTest(t=t, dt=dt):
                seen = []
                def rhs(at, y):
                    seen.append(tuple(x.hex() for x in (at, *y)))
                    return at + y[1], y[0] - at
                observed = rk4_step(rhs, t, (-0.0, 1.2), dt)
                self.assertEqual(tuple(seen), stages)
                self.assertEqual(tuple(x.hex() for x in observed), result)

    def test_stage_overflow_keeps_error_label_and_stops_before_rhs(self):
        # k2 can fail in time and state together; time has priority.
        # k3 and k4 still need distinct state checks after a finite midpoint.
        for t, dt, initial, rates, label, calls_expected in (
            (1.6e308, 4e307, 1e308, (1e308,), "k2 time", 1),
            (0.0, 4.0, 1e308, (1e308,), "k2 state", 1),
            (0.0, 4.0, 1e308, (0.0, 1e308), "k3 state", 2),
            (0.0, 4.0, 1e308, (0.0, 0.0, 1e308), "k4 state", 3),
            (1.6e308, 2e307, 0.0, (0.0, 0.0, 0.0), "k4 time", 3),
            (0.0, 1.0, 0.0, (1e308,) * 4, "RK4 result", 4),
        ):
            with self.subTest(label=label):
                seen = []
                def rhs(at, y):
                    seen.append(at)
                    return (rates[len(seen) - 1],)
                with self.assertRaisesRegex(ValueError, label):
                    rk4_step(rhs, t, (initial,), dt)
                self.assertEqual(len(seen), calls_expected)

    def test_input_conversion_and_stage_derivative_validation_survive(self):
        class FloatLike(float):
            def __float__(self):
                return 2.5

        def rhs(t, y):
            self.assertIs(type(t), float)
            self.assertTrue(all(type(x) is float for x in y))
            return (0,)
        self.assertEqual(rk4_step(rhs, FloatLike(0), (FloatLike(1),), 1), (2.5,))
        for stage in range(1, 5):
            for bad in (True, "0", 10**1000, float("nan"), float("inf")):
                with self.subTest(stage=stage, kind=type(bad).__name__):
                    calls = []
                    def invalid(t, y):
                        calls.append(t)
                        return (bad if len(calls) == stage else 0.0,)
                    with self.assertRaisesRegex(ValueError, rf"k{stage} derivative\[0\]"):
                        rk4_step(invalid, 0, (1,), 1)
                    self.assertEqual(len(calls), stage)


if __name__ == "__main__":
    unittest.main()
