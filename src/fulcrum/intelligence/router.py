"""Deterministic Fulcrum Intelligence Router for classifying tasks and selecting subsystems."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class RouteDecision:
    task_type: str
    languages: tuple[str, ...]
    subsystems: tuple[str, ...]
    skills: tuple[str, ...]
    requires_verification: bool = True


class TaskRouter:
    """Routes user tasks deterministically without requiring an LLM call."""

    @staticmethod
    def route(task: str) -> RouteDecision:
        t = task.lower()
        langs: list[str] = []
        if any(k in t for k in ("python", "fastapi", "pytest", "django", "flask")):
            langs.append("python")
        if any(k in t for k in ("next.js", "nextjs", "typescript", "react", "ts")):
            langs.append("typescript")
        if any(k in t for k in ("rust", "cargo", "wgpu")):
            langs.append("rust")
        if any(k in t for k in ("go ", "golang")):
            langs.append("go")

        if any(k in t for k in ("3d", "mesh", "gltf", "obj", "building", "sphere", "здани")):
            return RouteDecision(
                task_type="3d-modeling",
                languages=tuple(langs or ["python"]),
                subsystems=("MeshTools", "SkillEngine", "VerificationPipeline"),
                skills=("fulcrum-intelligence", "gamedev-3d"),
            )
        if any(k in t for k in ("game", "ecs", "prototype", "игр", "уровен")):
            return RouteDecision(
                task_type="gamedev",
                languages=tuple(langs or ["python"]),
                subsystems=("ECS", "MeshTools", "CodeScaffolder", "VerificationPipeline"),
                skills=("fulcrum-intelligence", "gamedev-3d"),
            )
        if any(k in t for k in ("auth", "security", "авторизац", "безопасн", "xss", "csrf")):
            return RouteDecision(
                task_type="security-implementation",
                languages=tuple(langs or ["typescript"]),
                subsystems=("IncrementalIndexer", "CodeGraph", "ContextEngine", "PatchEngine", "SecurityEngine", "VerificationPipeline"),
                skills=("fulcrum-intelligence", "security-hardening", "code-audit"),
            )
        return RouteDecision(
            task_type="engineering",
            languages=tuple(langs or ["python"]),
            subsystems=("IncrementalIndexer", "ContextEngine", "PatchEngine", "VerificationPipeline"),
            skills=("fulcrum-intelligence", "token-efficiency", "test-generation"),
        )
