"""Behavioral checks for the shared fixed-step RK4 primitive."""

import math, unittest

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


if __name__ == "__main__":
    unittest.main()
