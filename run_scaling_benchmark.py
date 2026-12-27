"""Scaling benchmark for greedy/auction allocators versus exact oracle."""
from __future__ import annotations

import json
import random
import time
from pathlib import Path
from statistics import mean

from auction_allocator import auction_assign
from exact_allocator import evaluate_allocation, exact_assign
from multi_agent_logistics_sim import Agent, Task, assign


def _instance(seed: int, agent_count: int, task_count: int):
    rng = random.Random(seed)
    agents = [
        Agent(f"A{i}", rng.uniform(-10, 10), rng.uniform(-10, 10), rng.randint(5, 12))
        for i in range(agent_count)
    ]
    tasks = [
        Task(f"T{i}", rng.uniform(-10, 10), rng.uniform(-10, 10), rng.randint(1, 5))
        for i in range(task_count)
    ]
    return agents, tasks


def _heuristic_metrics(agents, tasks, assignments):
    metrics = evaluate_allocation(agents, tasks, assignments)
    return len(metrics["unassigned"]), metrics["total_travel_distance"]


def run_scaling_benchmark(
    seeds=range(5),
    sizes=((3, 6), (4, 8), (5, 10), (6, 12)),
    node_limit=100000,
):
    seed_list = list(seeds)
    size_list = list(sizes)
    if len(seed_list) < 2 or len(set(seed_list)) != len(seed_list):
        raise ValueError("at least two unique seeds are required")
    if any(isinstance(seed, bool) or not isinstance(seed, int) for seed in seed_list):
        raise ValueError("seeds must be integers")
    if not size_list or any(
        not isinstance(pair, (tuple, list)) or len(pair) != 2
        or any(isinstance(x, bool) or not isinstance(x, int) for x in pair)
        or not 1 <= pair[0] <= 8 or not 1 <= pair[1] <= 12
        for pair in size_list
    ):
        raise ValueError("sizes must contain (agent_count<=8, task_count<=12) pairs")
    if isinstance(node_limit, bool) or not isinstance(node_limit, int) or node_limit < 1:
        raise ValueError("node_limit must be positive")

    rows = []
    summary = {}
    for agent_count, task_count in size_list:
        group = []
        for seed in seed_list:
            agents, tasks = _instance(seed * 1009 + agent_count * 31 + task_count, agent_count, task_count)

            start = time.perf_counter()
            greedy = assign(agents, tasks)
            greedy_seconds = time.perf_counter() - start
            greedy_unassigned, greedy_distance = _heuristic_metrics(
                agents, tasks, greedy["assignments"]
            )

            start = time.perf_counter()
            auction = auction_assign(agents, tasks)
            auction_seconds = time.perf_counter() - start
            auction_unassigned, auction_distance = _heuristic_metrics(
                agents, tasks, auction["assignments"]
            )

            exact_seconds = None
            exact = None
            exact_status = "optimal"
            try:
                start = time.perf_counter()
                exact = exact_assign(
                    agents, tasks, max_tasks=12, max_agents=8, node_limit=node_limit
                )
                exact_seconds = time.perf_counter() - start
            except ValueError as exc:
                if "node limit exceeded" not in str(exc):
                    raise
                exact_status = "node_limit_exceeded"
                exact_seconds = time.perf_counter() - start

            row = {
                "seed": seed,
                "agent_count": agent_count,
                "task_count": task_count,
                "node_limit": node_limit,
                "greedy_seconds": greedy_seconds,
                "auction_seconds": auction_seconds,
                "exact_seconds": exact_seconds,
                "exact_status": exact_status,
                "exact_search_nodes": exact["search_nodes"] if exact else None,
                "greedy_unassigned": greedy_unassigned,
                "auction_unassigned": auction_unassigned,
                "exact_unassigned": len(exact["unassigned"]) if exact else None,
                "greedy_travel_distance": greedy_distance,
                "auction_travel_distance": auction_distance,
                "exact_travel_distance": exact["total_travel_distance"] if exact else None,
            }
            if exact:
                exact_unassigned = len(exact["unassigned"])
                row["greedy_task_count_gap"] = greedy_unassigned - exact_unassigned
                row["auction_task_count_gap"] = auction_unassigned - exact_unassigned
                row["greedy_travel_gap_same_coverage"] = (
                    greedy_distance - exact["total_travel_distance"]
                    if greedy_unassigned == exact_unassigned else None
                )
                row["auction_travel_gap_same_coverage"] = (
                    auction_distance - exact["total_travel_distance"]
                    if auction_unassigned == exact_unassigned else None
                )
            group.append(row)
            rows.append(row)

        solved = [row for row in group if row["exact_status"] == "optimal"]
        summary[f"{agent_count}x{task_count}"] = {
            "instances": len(group),
            "exact_solved": len(solved),
            "exact_cutoff_count": len(group) - len(solved),
            "exact_completion_rate": len(solved) / len(group),
            "mean_exact_seconds_solved": mean(row["exact_seconds"] for row in solved) if solved else None,
            "max_exact_seconds_solved": max(row["exact_seconds"] for row in solved) if solved else None,
            "mean_exact_search_nodes_solved": mean(row["exact_search_nodes"] for row in solved) if solved else None,
            "mean_greedy_task_gap": mean(row["greedy_task_count_gap"] for row in solved) if solved else None,
            "mean_auction_task_gap": mean(row["auction_task_count_gap"] for row in solved) if solved else None,
            "mean_greedy_travel_gap_same_coverage": mean(
                [row["greedy_travel_gap_same_coverage"] for row in solved
                 if row["greedy_travel_gap_same_coverage"] is not None]
            ) if any(row["greedy_travel_gap_same_coverage"] is not None for row in solved) else None,
            "mean_auction_travel_gap_same_coverage": mean(
                [row["auction_travel_gap_same_coverage"] for row in solved
                 if row["auction_travel_gap_same_coverage"] is not None]
            ) if any(row["auction_travel_gap_same_coverage"] is not None for row in solved) else None,
        }

    return {
        "protocol": {
            "seeds": seed_list,
            "sizes_agent_x_task": [list(pair) for pair in size_list],
            "exact_node_limit": node_limit,
            "objective": "lexicographically minimize unassigned task count, then sequential Euclidean travel distance",
            "heuristics": ["sequential nearest-feasible greedy", "sequential auction"],
            "limitations": "exact search is exponential and node-limited; cutoffs are reported, not treated as optimal results",
        },
        "summary_by_size": summary,
        "per_instance": rows,
        "limitations": [
            "synthetic Euclidean locations and capacities only",
            "no roads, time windows, congestion or stochastic travel",
            "exact solver is exponential; node-limit cases have no optimality certificate",
            "runtime is CI-runner dependent",
        ],
    }


if __name__ == "__main__":
    result = run_scaling_benchmark()
    output = Path("results/allocator_scaling_benchmark.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary_by_size"], indent=2, sort_keys=True))
