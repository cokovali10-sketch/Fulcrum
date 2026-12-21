"""Safe atomic PatchEngine with diff preview, PathGuard, and rollback."""

from __future__ import annotations

import shutil
from pathlib import Path

from fulcrum.intelligence.token_optimizer import compact_diff
from fulcrum.security.path_guard import PathGuard


class PatchEngine:
    """Applies file edits atomically within workspace boundaries with backup/rollback."""

    def __init__(self, workspace: Path) -> None:
        self.guard = PathGuard(workspace)
        self.backup_dir = self.guard.root / ".fulcrum" / "backups"

    def preview(self, rel_path: str, new_content: str) -> str:
        target = self.guard.resolve_safe(rel_path)
        old_content = target.read_text(encoding="utf-8") if target.exists() else ""
        return compact_diff(old_content, new_content, filename=rel_path)

    def apply(self, rel_path: str, new_content: str) -> Path:
        target = self.guard.resolve_safe(rel_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            backup_path = self.backup_dir / (rel_path.replace("/", "_").replace("\\", "_") + ".bak")
            shutil.copy2(target, backup_path)
        tmp_path = target.with_suffix(target.suffix + ".tmp")
        tmp_path.write_text(new_content, encoding="utf-8")
        tmp_path.replace(target)
        return target

    def rollback(self, rel_path: str) -> bool:
        target = self.guard.resolve_safe(rel_path)
        backup_path = self.backup_dir / (rel_path.replace("/", "_").replace("\\", "_") + ".bak")
        if not backup_path.exists():
            return False
        shutil.copy2(backup_path, target)
        return True
