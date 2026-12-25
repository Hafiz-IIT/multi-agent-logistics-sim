"""Exact small-instance benchmark for the sequential logistics allocator.

Objective is lexicographic: maximize the number of assigned tasks, then
minimize total travel distance under the simulator's sequential repositioning
semantics. This is an exponential reference solver, not a production planner.
"""
from __future__ import annotations

from math import hypot, isfinite
from typing import Any

from multi_agent_logistics_sim import Agent, Task, prepare_allocation_inputs


def _ordered_tasks(tasks: list[Task]) -> list[Task]:
    return sorted(tasks, key=lambda task: (-task.load, task.task_id))


def evaluate_allocation(
    agents: list[Agent], tasks: list[Task], assignments: dict[str, str]
) -> dict[str, Any]:
    """Replay an assignment and compute feasibility and travel cost."""
    working = prepare_allocation_inputs(agents, tasks)
    if not isinstance(assignments, dict):
        raise ValueError("assignments must be a mapping of task IDs to agent names")
    task_by_id = {task.task_id: task for task in tasks}
    agent_by_name = {agent.name: agent for agent in working}
    if set(assignments) - set(task_by_id):
        raise ValueError("assignments contain unknown task IDs")
    if any(name not in agent_by_name for name in assignments.values()):
        raise ValueError("assignments contain unknown agent names")
    total_distance = 0.0
    unassigned = []
    for task in _ordered_tasks(tasks):
        name = assignments.get(task.task_id)
        if name is None:
            unassigned.append(task.task_id)
            continue
        agent = agent_by_name[name]
        if agent.remaining_capacity < task.load:
            raise ValueError(f"assignment exceeds capacity for task {task.task_id}")
        leg = hypot(agent.x - task.x, agent.y - task.y)
        if not isfinite(leg):
            raise OverflowError("assignment travel distance is not finite")
        total_distance += leg
        if not isfinite(total_distance):
            raise OverflowError("total travel distance is not finite")
        agent.remaining_capacity -= task.load
        agent.x, agent.y = task.x, task.y
    return {"unassigned": unassigned, "total_travel_distance": total_distance}


def exact_assign(
    agents: list[Agent],
    tasks: list[Task],
    *,
    max_tasks: int = 12,
    max_agents: int = 8,
    node_limit: int = 250000,
) -> dict[str, Any]:
    """Exhaustively solve small allocation instances with deterministic ties."""
    working = prepare_allocation_inputs(agents, tasks)
    if isinstance(max_tasks, bool) or not isinstance(max_tasks, int) or max_tasks < 0:
        raise ValueError("max_tasks must be a non-negative integer")
    if isinstance(max_agents, bool) or not isinstance(max_agents, int) or max_agents < 0:
        raise ValueError("max_agents must be a non-negative integer")
    if isinstance(node_limit, bool) or not isinstance(node_limit, int) or node_limit < 1:
        raise ValueError("node_limit must be a positive integer")
    if len(tasks) > max_tasks or len(working) > max_agents:
        raise ValueError("instance exceeds exact solver size limits")
    ordered = _ordered_tasks(tasks)
    states = {agent.name: (agent.x, agent.y, agent.remaining_capacity) for agent in working}
    names = sorted(states)
    best: tuple[int, float, tuple[tuple[str, str], ...]] | None = None
    best_assignments: dict[str, str] = {}
    nodes = 0

    def search(index: int, state: dict[str, tuple[float, float, float]],
               chosen: dict[str, str], unassigned_count: int, distance_sum: float) -> None:
        nonlocal best, best_assignments, nodes
        nodes += 1
        if nodes > node_limit:
            raise ValueError("exact solver node limit exceeded; no optimal result returned")
        if best is not None:
            if unassigned_count > best[0] or (
                unassigned_count == best[0] and distance_sum >= best[1]
            ):
                return
        if index == len(ordered):
            signature = tuple((task.task_id, chosen.get(task.task_id, "~")) for task in ordered)
            candidate = (unassigned_count, distance_sum, signature)
            if best is None or candidate < best:
                best = candidate
                best_assignments = dict(chosen)
            return

        task = ordered[index]
        # The unassigned branch is explicit; the objective penalizes it first.
        search(index + 1, state, chosen, unassigned_count + 1, distance_sum)
        for name in names:
            x, y, capacity = state[name]
            if capacity < task.load:
                continue
            leg = hypot(x - task.x, y - task.y)
            next_distance = distance_sum + leg
            if not isfinite(next_distance):
                raise OverflowError("exact search travel distance is not finite")
            next_state = dict(state)
            next_state[name] = (task.x, task.y, capacity - task.load)
            chosen[task.task_id] = name
            search(index + 1, next_state, chosen, unassigned_count, next_distance)
            del chosen[task.task_id]

    search(0, states, {}, 0, 0.0)
    if best is None:
        raise RuntimeError("exact search did not produce a solution")
    unassigned = [task.task_id for task in ordered if task.task_id not in best_assignments]
    return {
        "assignments": best_assignments,
        "unassigned": unassigned,
        "total_travel_distance": best[1],
        "objective": {"unassigned_count": best[0], "travel_distance": best[1]},
        "search_nodes": nodes,
        "optimal": True,
        "objective_definition": "minimize (unassigned task count, then total travel distance)",
    }


def compare_greedy_to_exact(agents: list[Agent], tasks: list[Task]) -> dict[str, Any]:
    """Report the heuristic's measured gap against the exact small-instance optimum."""
    from multi_agent_logistics_sim import assign

    greedy = assign(agents, tasks)
    greedy_metrics = evaluate_allocation(agents, tasks, greedy["assignments"])
    exact = exact_assign(agents, tasks)
    greedy_objective = (len(greedy_metrics["unassigned"]), greedy_metrics["total_travel_distance"])
    exact_objective = (len(exact["unassigned"]), exact["total_travel_distance"])
    return {
        "greedy": {**greedy, **greedy_metrics, "objective": greedy_objective},
        "exact": exact,
        "travel_distance_gap": greedy_objective[1] - exact_objective[1]
            if greedy_objective[0] == exact_objective[0] else None,
        "task_count_gap": greedy_objective[0] - exact_objective[0],
    }
