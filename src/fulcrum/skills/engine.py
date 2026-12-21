"""Skill validation and task-based recommendation engine."""

from __future__ import annotations

from dataclasses import dataclass

from fulcrum.registry import FulcrumRegistry, SkillSpec


@dataclass(frozen=True)
class SkillRecommendation:
    skill: SkillSpec
    score: int
    reason: str


def validate_skill(skill: SkillSpec) -> list[str]:
    """Return a list of validation errors for a SkillSpec (empty if valid)."""
    errors: list[str] = []
    if not skill.name.strip():
        errors.append("Skill name must not be empty")
    if not skill.description.strip():
        errors.append(f"Skill '{skill.name}' must have a description")
    if not skill.category.strip():
        errors.append(f"Skill '{skill.name}' must have a category")
    return errors


class SkillRecommender:
    """Recommends relevant skills for a task without loading all skills."""

    def __init__(self, registry: FulcrumRegistry) -> None:
        self.registry = registry

    def recommend(self, task: str, limit: int = 3) -> list[SkillRecommendation]:
        tokens = {t.strip(".,:;!?").lower() for t in task.split() if len(t) > 2}
        scored: list[SkillRecommendation] = []
        for skill in self.registry.list_skills():
            score = 0
            matched: list[str] = []
            haystack_tags = {t.lower() for t in skill.tags}
            for tok in tokens:
                if tok in skill.name.lower():
                    score += 3
                    matched.append(f"name:{tok}")
                if tok in haystack_tags:
                    score += 2
                    matched.append(f"tag:{tok}")
                if tok in skill.description.lower():
                    score += 1
                    matched.append(f"desc:{tok}")
            if score > 0:
                scored.append(SkillRecommendation(skill, score, ", ".join(sorted(set(matched)))))
        scored.sort(key=lambda r: r.score, reverse=True)
        return scored[:limit]
