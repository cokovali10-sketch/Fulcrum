"""Centralized configuration for Fulcrum."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from fulcrum.core.exceptions import FulcrumError


@dataclass(frozen=True)
class FulcrumConfig:
    """Runtime configuration for Fulcrum."""

    workspace: Path = field(default_factory=Path.cwd)
    skills_dir: Path | None = None
    memory_path: Path | None = None
    max_file_size_mb: int = 10
    enable_pytest: bool = True

    def resolved_workspace(self) -> Path:
        return self.workspace.resolve()

    def resolved_memory_path(self) -> Path:
        if self.memory_path is not None:
            return self.memory_path.resolve()
        return self.resolved_workspace() / ".fulcrum" / "memory.jsonl"

    def validate(self) -> None:
        if self.max_file_size_mb <= 0:
            raise FulcrumError("max_file_size_mb must be positive")
        if not self.resolved_workspace().exists():
            raise FulcrumError(f"Workspace does not exist: {self.workspace}")

    @classmethod
    def from_env(cls, workspace: Path | None = None) -> FulcrumConfig:
        ws = workspace or Path(os.environ.get("FULCRUM_WORKSPACE", Path.cwd()))
        skills_env = os.environ.get("FULCRUM_SKILLS_DIR")
        mem_env = os.environ.get("FULCRUM_MEMORY_PATH")
        max_mb = int(os.environ.get("FULCRUM_MAX_FILE_MB", "10"))
        return cls(
            workspace=ws,
            skills_dir=Path(skills_env) if skills_env else None,
            memory_path=Path(mem_env) if mem_env else None,
            max_file_size_mb=max_mb,
        )
