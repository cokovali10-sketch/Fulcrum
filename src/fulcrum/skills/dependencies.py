"""Skill dependency graph, cycle detection, and topological resolution."""

from __future__ import annotations

from fulcrum.core.exceptions import SkillValidationError


class SkillDependencyGraph:
    """Directed dependency graph for skills with cycle detection."""

    def __init__(self) -> None:
        self._deps: dict[str, list[str]] = {}

    def add_skill(self, name: str, depends_on: list[str] | tuple[str, ...] = ()) -> None:
        self._deps[name] = list(depends_on)

    def resolve(self, target: str) -> list[str]:
        """Return topological load order for target skill, raising on cycles or missing deps."""
        visited: set[str] = set()
        visiting: set[str] = set()
        order: list[str] = []

        def dfs(node: str) -> None:
            if node in visited:
                return
            if node in visiting:
                raise SkillValidationError(f"Circular skill dependency detected involving '{node}'")
            if node not in self._deps:
                raise SkillValidationError(f"Missing skill dependency: '{node}'")
            visiting.add(node)
            for dep in self._deps[node]:
                dfs(dep)
            visiting.remove(node)
            visited.add(node)
            order.append(node)

        dfs(target)
        return order
