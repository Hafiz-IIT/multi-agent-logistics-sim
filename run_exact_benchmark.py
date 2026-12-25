"""Benchmark greedy logistics allocation against an exact small-instance oracle."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from statistics import mean, median, pstdev

from exact_allocator import compare_greedy_to_exact
from multi_agent_logistics_sim import Agent, Task


def run_benchmark(seeds=range(100), agent_count=3, task_count=6):
    seed_list = list(seeds)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if isinstance(agent_count, bool) or not isinstance(agent_count, int) or agent_count < 1:
        raise ValueError("agent_count must be positive")
    if isinstance(task_count, bool) or not isinstance(task_count, int) or not 1 <= task_count <= 12:
        raise ValueError("task_count must be between 1 and 12")

    rows = []
    for seed in seed_list:
        rng = random.Random(seed)
        agents = [
            Agent(f"A{i}", rng.uniform(-10, 10), rng.uniform(-10, 10), rng.randint(5, 12))
            for i in range(agent_count)
        ]
        tasks = [
            Task(f"T{i}", rng.uniform(-10, 10), rng.uniform(-10, 10), rng.randint(1, 5))
            for i in range(task_count)
        ]
        result = compare_greedy_to_exact(agents, tasks)
        greedy, exact = result["greedy"], result["exact"]
        coverage_gap = result["task_count_gap"]
        travel_gap = result["travel_distance_gap"]
        objective_match = coverage_gap == 0 and travel_gap is not None and abs(travel_gap) <= 1e-9
        rows.append({
            "seed": seed,
            "greedy_unassigned": len(greedy["unassigned"]),
            "exact_unassigned": len(exact["unassigned"]),
            "greedy_travel_distance": greedy["total_travel_distance"],
            "exact_travel_distance": exact["total_travel_distance"],
            "unassigned_task_gap": coverage_gap,
            "travel_distance_gap_when_same_coverage": travel_gap,
            "greedy_matches_exact_objective": objective_match,
            "exact_search_nodes": exact["search_nodes"],
        })

    coverage_gaps = [row["unassigned_task_gap"] for row in rows]
    travel_gaps = [row["travel_distance_gap_when_same_coverage"] for row in rows
                   if row["travel_distance_gap_when_same_coverage"] is not None]
    summary = {
        "instances": len(rows),
        "greedy_matches_exact_objective": sum(row["greedy_matches_exact_objective"] for row in rows),
        "objective_match_rate": mean(float(row["greedy_matches_exact_objective"]) for row in rows),
        "mean_unassigned_task_gap": mean(coverage_gaps),
        "max_unassigned_task_gap": max(coverage_gaps),
        "mean_travel_distance_gap_same_coverage": mean(travel_gaps) if travel_gaps else None,
        "median_travel_distance_gap_same_coverage": median(travel_gaps) if travel_gaps else None,
        "travel_comparable_instances": len(travel_gaps),
        "mean_exact_search_nodes": mean(row["exact_search_nodes"] for row in rows),
    }
    return {
        "protocol": {
            "seeds": seed_list,
            "agent_count": agent_count,
            "task_count": task_count,
            "objective": "lexicographically minimize unassigned task count, then total sequential Euclidean travel distance",
            "task_order": "descending load, then task ID",
            "random_generator": "Python random.Random with one deterministic stream per seed",
        },
        "summary": summary,
        "per_instance": rows,
        "limitations": [
            "synthetic Euclidean locations and capacities only",
            "sequential repositioning semantics; no roads, time windows or congestion",
            "exact solver is exponential and limited to small instances",
            "greedy-vs-exact performance on this generator is not a population guarantee",
        ],
    }


if __name__ == "__main__":
    result = run_benchmark()
    output = Path("results/greedy_vs_exact_100_instances.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
