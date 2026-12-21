"""Skill & Tool Registry for AI agents."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Any


@dataclass(frozen=True)
class SkillSpec:
    name: str
    description: str
    category: str
    tags: tuple[str, ...] = ()
    path: Path | None = None


@dataclass
class ToolSpec:
    name: str
    description: str
    handler: Callable[..., Any]
    tags: tuple[str, ...] = ()


class FulcrumRegistry:
    """Central registry for agent skills and executable tools."""

    def __init__(self) -> None:
        self._skills: dict[str, SkillSpec] = {}
        self._tools: dict[str, ToolSpec] = {}

    def register_skill(self, skill: SkillSpec) -> None:
        if not skill.name.strip():
            raise ValueError("Skill name cannot be empty")
        self._skills[skill.name] = skill

    def register_tool(self, tool: ToolSpec) -> None:
        if not tool.name.strip():
            raise ValueError("Tool name cannot be empty")
        self._tools[tool.name] = tool

    def list_skills(self) -> list[SkillSpec]:
        return list(self._skills.values())

    def list_tools(self) -> list[ToolSpec]:
        return list(self._tools.values())

    def search(self, query: str) -> dict[str, list[Any]]:
        q = query.strip().lower()
        skills = [
            s for s in self._skills.values()
            if q in s.name.lower()
            or q in s.description.lower()
            or q in s.category.lower()
            or any(q in t.lower() for t in s.tags)
        ]
        tools = [
            t for t in self._tools.values()
            if q in t.name.lower()
            or q in t.description.lower()
            or any(q in tag.lower() for tag in t.tags)
        ]
        return {"skills": skills, "tools": tools}

    def invoke_tool(self, tool_name: str, /, **kwargs: Any) -> Any:
        if tool_name not in self._tools:
            raise KeyError(f"Unknown tool: {tool_name}")
        return self._tools[tool_name].handler(**kwargs)
