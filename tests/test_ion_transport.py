"""Integer reaction/transport operations without chemistry-specific kinetics."""
import unittest

from fluidlib.ion_transport import packet_charge, reaction_step, transfer_packets


class IonTransportTests(unittest.TestCase):
    def test_transfer_clamps_to_source_and_preserves_large_integer_count(self):
        state = {"left": 2**80 + 1, "right": 2}
        total = sum(state.values())
        self.assertEqual(transfer_packets(state, "left", "right", 3), 3)
        self.assertEqual(state, {"left": 2**80 - 2, "right": 5})
        self.assertEqual(transfer_packets(state, "left", "right", 2**81), 2**80 - 2)
        self.assertEqual(state, {"left": 0, "right": total})
        self.assertEqual(transfer_packets(state, "left", "right", 7), 0)
        self.assertEqual(transfer_packets(state, "right", "left", 1), 1)
        self.assertEqual(sum(state.values()), total)

    def test_lithium_insertion_consumes_electron_and_ion(self):
        state = {"Li+": 7, "e-": 3, "CoO2": 9, "LiCoO2": 0}
        charges = {"Li+": 1, "e-": -1, "CoO2": 0, "LiCoO2": 0}
        reaction = {"Li+": -1, "e-": -1, "CoO2": -1, "LiCoO2": 1}
        initial_charge = packet_charge(state, charges)
        self.assertEqual(reaction_step(state, reaction, 2), 2)
        self.assertEqual(reaction_step(state, reaction, 9), 1)
        self.assertEqual(reaction_step(state, reaction, 9), 0)
        self.assertEqual(state, {"Li+": 4, "e-": 0, "CoO2": 6, "LiCoO2": 3})
        self.assertEqual(packet_charge(state, charges), initial_charge)

    def test_water_reaction_uses_nonunit_coefficients_and_preserves_elements(self):
        state = {"H2O": 5, "H2": 0, "O2": 0}
        reaction = {"H2O": -2, "H2": 2, "O2": 1}
        self.assertEqual(reaction_step(state, reaction, 10), 2)
        self.assertEqual(state, {"H2O": 1, "H2": 4, "O2": 2})
        self.assertEqual(2 * state["H2O"] + 2 * state["H2"], 10)
        self.assertEqual(state["H2O"] + 2 * state["O2"], 5)
        self.assertEqual(reaction_step(state, reaction, 10), 0)

    def test_charge_and_failed_validation_do_not_change_inventory(self):
        for bad in (-1, 0.5, 1.0, True, None, "2", float("nan")):
            state = {"a": 5, "b": 0}
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                reaction_step(state, {"a": -1, "b": 1}, bad)
            self.assertEqual(state, {"a": 5, "b": 0})
        for reaction in ({"a": -1, "b": True}, {"a": -1, "c": 1}, {"a": -1},
                         {"a": -1, "b": 0}, {"a": -1, "b": 0.5}):
            state = {"a": 5, "b": 0}
            with self.subTest(reaction=reaction), self.assertRaises(ValueError):
                reaction_step(state, reaction, 2)
            self.assertEqual(state, {"a": 5, "b": 0})
        state = {"a": 5, "b": -1}
        with self.assertRaises(ValueError):
            transfer_packets(state, "a", "b", 2)
        self.assertEqual(state, {"a": 5, "b": -1})
        with self.assertRaises(ValueError):
            transfer_packets({"a": 1}, "a", "a", 1)
        with self.assertRaises(ValueError):
            packet_charge({"a": 1}, {"a": True})
        self.assertEqual(packet_charge({"a": 2**80, "b": 2**81, "c": 3},
                                       {"a": 2, "b": -1, "c": -1}), -3)


if __name__ == "__main__":
    unittest.main()
