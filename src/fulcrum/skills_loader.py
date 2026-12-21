"""Markdown SKILL.md loader with frontmatter parsing."""

from __future__ import annotations

from pathlib import Path
from fulcrum.registry import FulcrumRegistry, SkillSpec


def parse_skill_markdown(text: str, path: Path | None = None) -> SkillSpec:
    """Parse a SKILL.md file with optional --- frontmatter ---."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    body_start = 0

    if lines and lines[0].strip() == "---":
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                body_start = idx + 1
                break
            if ":" in lines[idx]:
                key, val = lines[idx].split(":", 1)
                meta[key.strip().lower()] = val.strip().strip('"').strip("'")

    name = meta.get("name") or (path.parent.name if path else "unnamed-skill")
    description = meta.get("description", "")
    if not description:
        for line in lines[body_start:]:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                description = stripped
                break

    category = meta.get("category", "general")
    raw_tags = meta.get("tags", "")
    tags = tuple(t.strip() for t in raw_tags.split(",") if t.strip())

    return SkillSpec(
        name=name,
        description=description,
        category=category,
        tags=tags,
        path=path,
    )


def load_skills_directory(root: Path, registry: FulcrumRegistry) -> list[SkillSpec]:
    """Recursively discover and register SKILL.md files under root."""
    loaded: list[SkillSpec] = []
    if not root.exists():
        return loaded

    for skill_file in sorted(root.rglob("SKILL.md")):
        spec = parse_skill_markdown(skill_file.read_text(encoding="utf-8"), path=skill_file)
        registry.register_skill(spec)
        loaded.append(spec)
    return loaded
