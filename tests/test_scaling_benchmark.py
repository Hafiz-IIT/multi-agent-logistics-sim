import unittest

from run_scaling_benchmark import run_scaling_benchmark


class AllocatorScalingBenchmarkTests(unittest.TestCase):
    def test_scaling_benchmark_reports_exact_gaps_and_runtime(self):
        result = run_scaling_benchmark(
            seeds=[1, 2, 3],
            sizes=((2, 3), (3, 5)),
            node_limit=20000,
        )
        self.assertEqual(set(result["summary_by_size"]), {"2x3", "3x5"})
        for summary in result["summary_by_size"].values():
            self.assertEqual(summary["exact_completion_rate"], 1.0)
            self.assertEqual(summary["exact_cutoff_count"], 0)
            self.assertGreaterEqual(summary["mean_exact_seconds_solved"], 0.0)

    def test_node_limit_cutoffs_are_reported_not_called_optimal(self):
        result = run_scaling_benchmark(
            seeds=[1, 2], sizes=((3, 8),), node_limit=1,
        )
        self.assertEqual(result["summary_by_size"]["3x8"]["exact_completion_rate"], 0.0)
        self.assertEqual(result["summary_by_size"]["3x8"]["exact_cutoff_count"], 2)
        self.assertTrue(all(x["exact_status"] == "node_limit_exceeded" for x in result["per_instance"]))

    def test_invalid_scaling_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            run_scaling_benchmark(seeds=[1, 2], sizes=((9, 6),))


if __name__ == "__main__":
    unittest.main()
