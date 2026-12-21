"""Token-budgeted, explainable Context Engine."""

from __future__ import annotations

from dataclasses import dataclass

from fulcrum.intelligence.incremental import IncrementalIndexer
from fulcrum.registry import FulcrumRegistry
from fulcrum.skills.engine import SkillRecommender


@dataclass(frozen=True)
class ContextPackage:
    skills: list[str]
    symbols: list[str]
    explanations: list[str]
    estimated_tokens: int


class ContextEngine:
    """Assembles relevant skills and symbols within a token budget."""

    def __init__(self, registry: FulcrumRegistry, indexer: IncrementalIndexer) -> None:
        self.recommender = SkillRecommender(registry)
        self.indexer = indexer

    def build_context(self, task: str, token_budget: int = 1000) -> ContextPackage:
        self.indexer.update()
        recs = self.recommender.recommend(task, limit=3)
        skills = [f"{r.skill.name}: {r.skill.description}" for r in recs]
        explanations = [f"skill '{r.skill.name}' matched ({r.reason})" for r in recs]

        tokens_used = sum(len(s) // 4 for s in skills)
        symbols: list[str] = []
        keywords = {w.strip(".,:;!?").lower() for w in task.split() if len(w) > 2}

        for sym in self.indexer.all_symbols():
            if any(k in sym.name.lower() or k in sym.file.lower() for k in keywords):
                line = f"{sym.file}:{sym.line} | {sym.signature}"
                cost = max(1, len(line) // 4)
                if tokens_used + cost > token_budget:
                    break
                symbols.append(line)
                explanations.append(f"symbol '{sym.name}' matched task keywords")
                tokens_used += cost

        return ContextPackage(
            skills=skills,
            symbols=symbols,
            explanations=explanations,
            estimated_tokens=tokens_used,
        )
