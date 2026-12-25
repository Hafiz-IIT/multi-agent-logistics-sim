import unittest

from exact_allocator import compare_greedy_to_exact, evaluate_allocation, exact_assign
from multi_agent_logistics_sim import Agent, Task


class ExactAllocatorTests(unittest.TestCase):
    def test_exact_solver_beats_greedy_on_constructed_counterexample(self):
        agents = [Agent("A", -9, -8, 5), Agent("B", -8, 1, 5)]
        tasks = [
            Task("T0", -5, -1, 3),
            Task("T1", 9, -4, 1),
            Task("T2", 8, -5, 4),
        ]
        result = compare_greedy_to_exact(agents, tasks)
        self.assertEqual(result["task_count_gap"], 0)
        self.assertGreater(result["travel_distance_gap"], 1.0)
        self.assertTrue(result["exact"]["optimal"])

    def test_exact_solver_respects_capacity_and_maximizes_task_count(self):
        agents = [Agent("A", 0, 0, 3)]
        tasks = [Task("T1", 1, 0, 2), Task("T2", 2, 0, 2)]
        result = exact_assign(agents, tasks)
        self.assertEqual(len(result["assignments"]), 1)
        self.assertEqual(len(result["unassigned"]), 1)

    def test_evaluator_rejects_infeasible_assignments(self):
        agents = [Agent("A", 0, 0, 1)]
        tasks = [Task("T", 1, 0, 2)]
        with self.assertRaises(ValueError):
            evaluate_allocation(agents, tasks, {"T": "A"})

    def test_exact_solver_size_and_node_limits_fail_closed(self):
        with self.assertRaises(ValueError):
            exact_assign([Agent("A", 0, 0, 2)], [Task("T", 0, 0, 1)], max_tasks=0)
        with self.assertRaises(ValueError):
            exact_assign([Agent("A", 0, 0, 2)], [Task("T", 0, 0, 1)], node_limit=1)

    def test_exact_solver_is_deterministic(self):
        agents = [Agent("B", 1, 0, 2), Agent("A", -1, 0, 2)]
        tasks = [Task("T", 0, 0, 1)]
        first = exact_assign(agents, tasks)
        second = exact_assign(agents, tasks)
        self.assertEqual(first["assignments"], second["assignments"])
        self.assertEqual(first["total_travel_distance"], second["total_travel_distance"])


if __name__ == "__main__":
    unittest.main()
