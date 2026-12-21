"""Modular Multi-Agent Runtime for task delegation and execution."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class AgentProfile:
    role: str
    description: str
    capabilities: tuple[str, ...]
    handler: Callable[[AgentTask], Any]


@dataclass
class AgentTask:
    task_id: str
    role: str
    payload: dict[str, Any]
    status: str = "pending"
    result: Any = None
    error: str | None = None


class AgentRuntime:
    """Coordinates registered agent profiles and executes delegated tasks."""

    def __init__(self) -> None:
        self._agents: dict[str, AgentProfile] = {}
        self._tasks: dict[str, AgentTask] = {}

    def register_agent(self, profile: AgentProfile) -> None:
        if not profile.role.strip():
            raise ValueError("Agent role cannot be empty")
        self._agents[profile.role] = profile

    def list_agents(self) -> list[AgentProfile]:
        return list(self._agents.values())

    def assign_task(self, role: str, payload: dict[str, Any] | None = None) -> AgentTask:
        if role not in self._agents:
            raise KeyError(f"Unknown agent role: {role}")
        task = AgentTask(task_id=uuid.uuid4().hex[:12], role=role, payload=payload or {})
        self._tasks[task.task_id] = task
        return task

    def execute_task(self, task_id: str) -> AgentTask:
        task = self._tasks[task_id]
        agent = self._agents[task.role]
        task.status = "running"
        try:
            task.result = agent.handler(task)
            task.status = "completed"
        except Exception as exc:
            task.error = str(exc)
            task.status = "failed"
        return task
