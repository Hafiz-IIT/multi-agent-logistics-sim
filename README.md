# Multi-Agent Logistics Simulator

<p align="center"><strong>Fleet Coordination Under Capacity Constraints</strong><br/><sub>Transparent allocation experiments for agents, tasks, travel and load.</sub></p>

<p align="center"><img src="https://img.shields.io/badge/status-reproducible%20simulation-blue" alt="Simulation"/> <img src="https://img.shields.io/badge/focus-multi--agent%20allocation-purple" alt="Allocation"/></p>

## Question

**How should logistics tasks be allocated when agents differ in location and remaining capacity?**

```
Agents + tasks
      ↓
Feasibility filter
      ↓
Distance / load score
      ↓
Assignment
      ↓
Capacity + location update
      ↓
Unassigned-task report
```

## Try it

```bash
python multi_agent_logistics_sim.py
python -m unittest discover -s tests -v
```

`auction_allocator.py` adds a bidding-based allocation strategy with explicit winning bids and unassigned tasks.

## Implemented

- agent position/capacity state
- task load/location state
- feasibility filtering
- distance scoring
- greedy allocation baseline
- auction-style allocation
- capacity updates
- explicit unassigned reporting
- deterministic CI

## Research boundary

Simulation only. No claim of deployment in a real fleet or optimality under real-world routing constraints.

Related: [Logistics Optimization Lab](https://github.com/Hafiz-IIT/logistics-optimization-lab) · [Port Operations Simulator](https://github.com/Hafiz-IIT/port-operations-simulator)


## Scaling and cutoff protocol

A second benchmark varies agent/task sizes (3×6, 4×8, 5×10, 6×12), measures greedy, auction and exact-solver runtime, and records task-count/travel-distance gaps when the exact oracle completes. The exact solver's node limit is explicit; cutoff cases are reported as unresolved, never labelled optimal. Results are archived with the existing 100-instance benchmark.


## Executed scaling and cutoff results

With a 100,000-node exact-search budget and five seeds per size, the exact solver completed 5/5 cases at 3×6 agents/tasks, 5/5 at 4×8, 4/5 at 5×10, and 0/5 at 6×12. All five 6×12 instances hit the node limit. Mean exact search nodes rose from 525 (3×6) to 5,234 (4×8) and 24,331 among solved 5×10 cases. The exact solver is therefore not a scalable oracle at the largest tested size. [CI run 52160223444](https://github.com/Hafiz-IIT/multi-agent-logistics-sim/actions/runs/52160223444).

The 100-instance small benchmark recorded 27% exact-objective matches for greedy, mean unassigned-task gap 0.04, and mean travel-distance gap 4.40 among 96 same-coverage cases. No exact optimality claim is made for node-limit cases.
