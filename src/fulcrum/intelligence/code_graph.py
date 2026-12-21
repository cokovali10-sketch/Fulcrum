"""Code relationship graph: imports, references, and change-impact analysis."""

from __future__ import annotations

import ast
from pathlib import Path

from fulcrum.context_indexer import SKIP_DIRS


class CodeGraph:
    """Static Python import and reference analyzer."""

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.resolve()

    def get_imports(self, file_path: Path) -> list[str]:
        tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
        imports: list[str] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.append(node.module)
        return sorted(set(imports))

    def find_references(self, symbol_name: str) -> list[tuple[str, int]]:
        """Return (relative_file, line_number) where symbol_name appears in Python files."""
        hits: list[tuple[str, int]] = []
        for py_file in sorted(self.workspace.rglob("*.py")):
            if any(p in SKIP_DIRS for p in py_file.parts):
                continue
            rel = str(py_file.relative_to(self.workspace))
            for lineno, line in enumerate(py_file.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
                if symbol_name in line:
                    hits.append((rel, lineno))
        return hits

    def analyze_impact(self, symbol_name: str) -> dict[str, object]:
        refs = self.find_references(symbol_name)
        affected_files = sorted({f for f, _ in refs})
        return {
            "symbol": symbol_name,
            "reference_count": len(refs),
            "affected_files": affected_files,
        }
