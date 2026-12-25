# Allocation Evaluation

## Objective

The simulator's sequential task order is preserved: tasks are processed by
descending load, then task ID. Assigning a task moves the selected agent to the
task location and reduces remaining capacity.

The exact reference solver minimizes the lexicographic objective:

1. number of unassigned tasks;
2. total travel distance.

This makes task coverage the primary objective and travel distance the
secondary objective. It is not the same as minimizing travel distance while
allowing arbitrary task rejection.

## Heuristic comparison

`compare_greedy_to_exact` evaluates the existing greedy allocator and the
exhaustive reference solver on the same input state. It reports task-count
difference and travel-distance gap when both serve the same number of tasks.
The exact search is deliberately bounded (12 tasks, 8 agents by default) and
fails rather than returning a partial result when its node budget is exceeded.

## Limitations

- The exact result is optimal only for this discrete sequential simulator and
  stated lexicographic objective.
- Euclidean distance is a simplified travel cost; roads, time windows, fuel,
  congestion, stochastic travel, and task precedence are not modeled.
- The exact solver is exponential and is intended only as a small-instance
  evaluation oracle, not a production dispatcher.
- A heuristic gap on one constructed instance is a counterexample, not a
  population-level performance estimate. Report results across a frozen
  instance suite before making general claims.


## Exact-oracle benchmark

`run_exact_benchmark.py` evaluates the greedy allocator against the exhaustive exact small-instance solver on 100 deterministic generated scenarios (three agents, six tasks by default). The objective is lexicographic: minimize unassigned task count first, then total sequential Euclidean travel distance. The benchmark reports task-coverage gaps, travel-distance gaps when coverage matches, objective-match rate, and exact-search node counts. CI executes the benchmark and archives all per-instance results. This measures the heuristic against an exact oracle for this simulator and generator only; it is not a production routing or global logistics optimality claim.
