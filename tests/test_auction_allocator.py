import unittest

from auction_allocator import auction_assign, bid
from multi_agent_logistics_sim import Agent, Task


class AuctionAllocatorTests(unittest.TestCase):
    def test_infeasible_agent_does_not_bid(self):
        self.assertIsNone(bid(Agent("A", 0, 0, 1), Task("T", 0, 0, 2)))

    def test_closer_agent_wins_when_capacity_equal(self):
        agents = [Agent("A", 0, 0, 5), Agent("B", 10, 0, 5)]
        result = auction_assign(agents, [Task("T", 1, 0, 1)])
        self.assertEqual(result["assignments"]["T"], "A")

    def test_invalid_penalty_and_duplicate_ids_are_rejected(self):
        with self.assertRaises(ValueError):
            bid(Agent("A", 0, 0, 1), Task("T", 0, 0, 1), load_penalty=-1)
        with self.assertRaises(ValueError):
            auction_assign([Agent("A", 0, 0, 1), Agent("A", 1, 1, 1)], [])
        with self.assertRaises(ValueError):
            auction_assign([Agent("A", 0, 0, 1)], [Task("T", 0, 0, 1), Task("T", 1, 1, 1)])

    def test_non_finite_agent_state_is_rejected(self):
        with self.assertRaises(ValueError):
            bid(Agent("A", float("nan"), 0, 1), Task("T", 0, 0, 1))

    def test_unassigned_task_is_explicit(self):
        result = auction_assign([Agent("A", 0, 0, 1)], [Task("T", 0, 0, 2)])
        self.assertEqual(result["unassigned"], ["T"])


if __name__ == "__main__":
    unittest.main()
