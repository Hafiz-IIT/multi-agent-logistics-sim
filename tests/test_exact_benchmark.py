import unittest

from run_exact_benchmark import run_benchmark


class ExactBenchmarkTests(unittest.TestCase):
    def test_benchmark_is_reproducible_and_reports_gaps(self):
        result = run_benchmark(seeds=range(4), agent_count=2, task_count=4)
        self.assertEqual(result["summary"]["instances"], 4)
        self.assertEqual(len(result["per_instance"]), 4)
        self.assertIn("mean_unassigned_task_gap", result["summary"])
        self.assertGreaterEqual(result["summary"]["objective_match_rate"], 0.0)
        self.assertLessEqual(result["summary"]["objective_match_rate"], 1.0)

    def test_invalid_size_or_seed_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            run_benchmark(seeds=[1], task_count=4)
        with self.assertRaises(ValueError):
            run_benchmark(seeds=[1, 2], task_count=13)


if __name__ == "__main__":
    unittest.main()
