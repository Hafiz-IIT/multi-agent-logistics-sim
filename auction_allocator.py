from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isfinite

from multi_agent_logistics_sim import Agent, Task


@dataclass(frozen=True)
class Bid:
    agent: str
    task_id: str
    score: float


def _finite(name: str, value: float) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError(f"{name} must be finite")


def bid(agent: Agent, task: Task, *, load_penalty: float = 0.1) -> Bid | None:
    for name, value in (("agent.x", agent.x), ("agent.y", agent.y),
                        ("agent.remaining_capacity", agent.remaining_capacity),
                        ("task.x", task.x), ("task.y", task.y), ("task.load", task.load),
                        ("load_penalty", load_penalty)):
        _finite(name, value)
    if not agent.name or not task.task_id:
        raise ValueError("agent name and task id must be non-empty")
    if agent.remaining_capacity < 0 or task.load < 0 or load_penalty < 0:
        raise ValueError("capacity, task load and load penalty must be non-negative")
    if agent.remaining_capacity < task.load:
        return None
    travel = hypot(agent.x - task.x, agent.y - task.y)
    utilization_penalty = load_penalty * (
        task.load / max(agent.remaining_capacity, 1e-12)
    )
    return Bid(agent.name, task.task_id, travel + utilization_penalty)


def auction_assign(
    agents: list[Agent],
    tasks: list[Task],
    *,
    load_penalty: float = 0.1,
) -> dict:
    """Allocate tasks greedily; mutates agent position and remaining capacity."""
    agent_names = [agent.name for agent in agents]
    task_ids = [task.task_id for task in tasks]
    if len(agent_names) != len(set(agent_names)):
        raise ValueError("agent names must be unique")
    if len(task_ids) != len(set(task_ids)):
        raise ValueError("task ids must be unique")
    assignments: dict[str, str] = {}
    winning_bids: dict[str, float] = {}
    unassigned: list[str] = []

    for task in sorted(tasks, key=lambda t: t.task_id):
        candidates = [
            candidate
            for agent in agents
            if (candidate := bid(agent, task, load_penalty=load_penalty)) is not None
        ]
        if not candidates:
            unassigned.append(task.task_id)
            continue

        winner = min(candidates, key=lambda b: (b.score, b.agent))
        agent = next(a for a in agents if a.name == winner.agent)
        assignments[task.task_id] = agent.name
        winning_bids[task.task_id] = winner.score
        agent.remaining_capacity -= task.load
        agent.x, agent.y = task.x, task.y

    return {
        "assignments": assignments,
        "winning_bids": winning_bids,
        "unassigned": unassigned,
    }
