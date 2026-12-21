"""Workspace path confinement and traversal protection."""

from __future__ import annotations

from pathlib import Path

from fulcrum.core.exceptions import SecurityPolicyError


class PathGuard:
    """Enforces that all accessed paths remain inside the workspace root."""

    def __init__(self, workspace_root: Path) -> None:
        self.root = workspace_root.resolve()

    def resolve_safe(self, target: Path | str) -> Path:
        candidate = Path(target)
        if not candidate.is_absolute():
            candidate = self.root / candidate
        resolved = candidate.resolve()
        if not resolved.is_relative_to(self.root):
            raise SecurityPolicyError(f"Path escapes workspace boundary: {resolved}")
        return resolved

    def is_safe(self, target: Path | str) -> bool:
        try:
            self.resolve_safe(target)
            return True
        except SecurityPolicyError:
            return False
