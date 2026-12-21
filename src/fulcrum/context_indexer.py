"""AST-based code symbol indexer and token-efficient context compressor."""

from __future__ import annotations

import ast
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SymbolInfo:
    kind: str
    name: str
    file: str
    line: int
    end_line: int
    signature: str
    doc: str = ""


def _format_args(args: ast.arguments) -> str:
    names = [a.arg for a in args.posonlyargs] + [a.arg for a in args.args]
    if args.vararg:
        names.append(f"*{args.vararg.arg}")
    names.extend(a.arg for a in args.kwonlyargs)
    if args.kwarg:
        names.append(f"**{args.kwarg.arg}")
    return ", ".join(names)


def index_python_file(path: Path, base_dir: Path | None = None) -> list[SymbolInfo]:
    """Extract top-level classes and functions from a Python file."""
    source = path.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(path))
    rel = str(path.relative_to(base_dir)) if base_dir else str(path)
    symbols: list[SymbolInfo] = []

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
            sig = f"{prefix} {node.name}({_format_args(node.args)})"
            doc = (ast.get_docstring(node) or "").splitlines()[0] if ast.get_docstring(node) else ""
            symbols.append(
                SymbolInfo(
                    kind="function",
                    name=node.name,
                    file=rel,
                    line=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    signature=sig,
                    doc=doc,
                )
            )
        elif isinstance(node, ast.ClassDef):
            doc = (ast.get_docstring(node) or "").splitlines()[0] if ast.get_docstring(node) else ""
            symbols.append(
                SymbolInfo(
                    kind="class",
                    name=node.name,
                    file=rel,
                    line=node.lineno,
                    end_line=node.end_lineno or node.lineno,
                    signature=f"class {node.name}",
                    doc=doc,
                )
            )
    return symbols


def index_directory(root: Path) -> list[SymbolInfo]:
    """Index all Python files under root, skipping __pycache__ and .venv."""
    results: list[SymbolInfo] = []
    for py_file in sorted(root.rglob("*.py")):
        if any(part in {"__pycache__", ".venv", "venv", ".git"} for part in py_file.parts):
            continue
        try:
            results.extend(index_python_file(py_file, base_dir=root))
        except SyntaxError:
            continue
    return results


def compress_symbols(symbols: list[SymbolInfo]) -> str:
    """Render a compact, token-efficient symbol map for LLM context."""
    lines: list[str] = []
    for s in symbols:
        doc_part = f" — {s.doc}" if s.doc else ""
        lines.append(f"{s.file}:{s.line}-{s.end_line} | {s.signature}{doc_part}")
    return "\n".join(lines)
