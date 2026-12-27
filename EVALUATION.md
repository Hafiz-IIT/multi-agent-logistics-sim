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


## Executed 100-instance result

CI run `51772880325` completed 100 generated instances (three agents, six tasks each). The greedy allocator matched the exact lexicographic objective in 27/100 instances (27%). Its mean unassigned-task gap was 0.04, with a maximum gap of one task. In the 96 instances where both methods served the same number of tasks, the mean greedy-minus-exact travel-distance gap was 4.4027 distance units. The exact solver explored a mean of 568.4 search nodes per instance. This is a generator-specific synthetic result; it does not establish performance on road networks, time windows, stochastic travel or operational dispatch.


## Scaling and exact-search cutoff experiment

`run_scaling_benchmark.py` evaluates 5 deterministic seeds at agent/task sizes 3×6, 4×8, 5×10 and 6×12. For each instance it times the sequential greedy heuristic, sequential auction, and exhaustive exact solver. It reports task-count gaps, travel-distance gaps when coverage matches, exact search nodes and node-limit cutoffs. The exact solver uses a 100,000-node budget; if the budget is exceeded, no optimality result is returned. This experiment measures scaling only for the synthetic sequential Euclidean allocator and does not establish fleet-scale performance.


## Executed scaling result

Five seeded instances per size were run with a 100,000-node exact-search budget:
- 3 agents × 6 tasks: 5/5 exact completions; mean 525 search nodes; mean exact runtime 0.00033 s.
- 4 × 8: 5/5; mean 5,234 nodes; mean 0.00285 s.
- 5 × 10: 4/5; one cutoff; mean 24,331 nodes among solved cases; mean 0.0130 s.
- 6 × 12: 0/5; all five hit the node limit.

These results expose the exponential search cutoff. No objective gap is reported when the exact oracle does not complete. The 100-instance small benchmark had 27/100 greedy exact-objective matches, mean unassigned-task gap 0.04, and mean travel-distance gap 4.40 across 96 comparable instances. [CI run 52160223444](https://github.com/Hafiz-IIT/multi-agent-logistics-sim/actions/runs/52160223444).
