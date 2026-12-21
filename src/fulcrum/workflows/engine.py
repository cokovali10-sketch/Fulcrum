"""Reusable Workflow Execution Engine with retries and checkpoints."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable


@dataclass(frozen=True)
class WorkflowStep:
    name: str
    action: Callable[[dict[str, Any]], Any]
    retries: int = 0


@dataclass
class WorkflowRun:
    workflow_name: str
    status: str = "pending"
    completed_steps: list[str] = field(default_factory=list)
    outputs: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


class WorkflowEngine:
    """Executes sequential workflows with retry policies and state tracking."""

    def __init__(self) -> None:
        self._workflows: dict[str, list[WorkflowStep]] = {}

    def register_workflow(self, name: str, steps: list[WorkflowStep]) -> None:
        if not name.strip():
            raise ValueError("Workflow name cannot be empty")
        self._workflows[name] = steps

    def list_workflows(self) -> list[str]:
        return list(self._workflows.keys())

    def run(self, name: str, context: dict[str, Any] | None = None) -> WorkflowRun:
        if name not in self._workflows:
            raise KeyError(f"Unknown workflow: {name}")
        ctx = dict(context or {})
        run_state = WorkflowRun(workflow_name=name, status="running")

        for step in self._workflows[name]:
            attempts = 0
            last_err: Exception | None = None
            while attempts <= step.retries:
                attempts += 1
                try:
                    out = step.action(ctx)
                    run_state.outputs[step.name] = out
                    ctx[step.name] = out
                    run_state.completed_steps.append(step.name)
                    last_err = None
                    break
                except Exception as exc:
                    last_err = exc
            if last_err is not None:
                run_state.status = "failed"
                run_state.error = f"{step.name}: {last_err}"
                return run_state

        run_state.status = "completed"
        return run_state
