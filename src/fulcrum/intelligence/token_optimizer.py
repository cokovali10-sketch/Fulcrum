"""Token optimization: AST code skeletonizer and compact diff previewer."""

from __future__ import annotations

import ast
import difflib
from pathlib import Path


def estimate_tokens(text: str) -> int:
    """Fast heuristic token estimator (~4 chars per token)."""
    return max(1, len(text) // 4) if text else 0


def skeletonize_python(source: str) -> str:
    """Strip function/method bodies to keep only imports, classes, signatures, and docstrings."""
    tree = ast.parse(source)
    lines = source.splitlines()
    out: list[str] = []

    for node in tree.body:
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            out.append(lines[node.lineno - 1])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            out.append(lines[node.lineno - 1])
            doc = ast.get_docstring(node)
            if doc:
                out.append(f'    """{doc.splitlines()[0]}"""')
            out.append("    ...")
        elif isinstance(node, ast.ClassDef):
            out.append(lines[node.lineno - 1])
            doc = ast.get_docstring(node)
            if doc:
                out.append(f'    """{doc.splitlines()[0]}"""')
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    out.append("    " + lines[item.lineno - 1].lstrip())
                    out.append("        ...")
    return "\n".join(out)


def compact_diff(old_text: str, new_text: str, filename: str = "file") -> str:
    """Return a concise unified diff between old_text and new_text."""
    diff = difflib.unified_diff(
        old_text.splitlines(),
        new_text.splitlines(),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
        lineterm="",
        n=2,
    )
    return "\n".join(diff)
