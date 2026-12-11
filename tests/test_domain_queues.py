import unittest

from fluidlib.domain_queues import simulate_domain_flow


class DomainQueuesTests(unittest.TestCase):
    def test_traffic_network_and_supply_conserve_packets_exactly(self):
        traffic = simulate_domain_flow("traffic", inflow_per_step=6, capacity_per_step=4, steps=10)
        self.assertTrue(traffic["conserved"])
        self.assertEqual(traffic["dropped"], 0)
        self.assertEqual(traffic["queued"], 20)

        network = simulate_domain_flow("network", inflow_per_step=6, capacity_per_step=4, buffer_limit=10, steps=10)
        self.assertTrue(network["conserved"])
        self.assertGreater(network["dropped"], 0)

        supply = simulate_domain_flow("supply", inflow_per_step=3, capacity_per_step=5, steps=10)
        self.assertTrue(supply["conserved"])
        self.assertEqual(supply["queued"], 0)
        self.assertEqual(supply["processed"], 30)

    def test_rejects_invalid_inputs(self):
        with self.assertRaises(ValueError):
            simulate_domain_flow("unknown")
        with self.assertRaises(ValueError):
            simulate_domain_flow("network", buffer_limit=0)
        with self.assertRaises(ValueError):
            simulate_domain_flow("traffic", steps=0)


if __name__ == "__main__":
    unittest.main()
