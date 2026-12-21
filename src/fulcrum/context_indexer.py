"""Polyglot code symbol indexer and token-efficient context compressor."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path

SKIP_DIRS = {"__pycache__", ".venv", "venv", ".git", "node_modules", "target", "dist", "build"}

_RUST_RE = re.compile(r"^\s*(?:pub(?:\([^)]+\))?\s+)?(?:async\s+)?(fn|struct|enum|trait|impl)\s+([A-Za-z_][A-Za-z0-9_]*)")
_GO_RE = re.compile(r"^\s*(?:func\s+(?:\([^)]+\)\s*)?([A-Za-z_][A-Za-z0-9_]*)|type\s+([A-Za-z_][A-Za-z0-9_]*)\s+(?:struct|interface))")
_TS_RE = re.compile(r"^\s*(?:export\s+)?(?:async\s+)?(?:(function|class|interface|type)\s+([A-Za-z_][A-Za-z0-9_]*)|const\s+([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(?:async\s+)?\()")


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
            symbols.append(SymbolInfo("function", node.name, rel, node.lineno, node.end_lineno or node.lineno, sig, doc))
        elif isinstance(node, ast.ClassDef):
            doc = (ast.get_docstring(node) or "").splitlines()[0] if ast.get_docstring(node) else ""
            symbols.append(SymbolInfo("class", node.name, rel, node.lineno, node.end_lineno or node.lineno, f"class {node.name}", doc))
    return symbols


def index_regex_file(path: Path, pattern: re.Pattern[str], base_dir: Path | None = None) -> list[SymbolInfo]:
    """Extract symbols from Rust, Go, or TypeScript/JavaScript files."""
    rel = str(path.relative_to(base_dir)) if base_dir else str(path)
    symbols: list[SymbolInfo] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
        m = pattern.match(line)
        if not m:
            continue
        groups = [g for g in m.groups() if g]
        kind = groups[0] if len(groups) > 1 else "symbol"
        name = groups[-1]
        symbols.append(SymbolInfo(kind, name, rel, lineno, lineno, line.strip()))
    return symbols


def index_directory(root: Path) -> list[SymbolInfo]:
    """Index Python, Rust, Go, and TS/JS files under root."""
    results: list[SymbolInfo] = []
    for file_path in sorted(root.rglob("*")):
        if not file_path.is_file() or any(part in SKIP_DIRS for part in file_path.parts):
            continue
        suffix = file_path.suffix.lower()
        try:
            if suffix == ".py":
                results.extend(index_python_file(file_path, base_dir=root))
            elif suffix == ".rs":
                results.extend(index_regex_file(file_path, _RUST_RE, base_dir=root))
            elif suffix == ".go":
                results.extend(index_regex_file(file_path, _GO_RE, base_dir=root))
            elif suffix in {".ts", ".tsx", ".js", ".jsx"}:
                results.extend(index_regex_file(file_path, _TS_RE, base_dir=root))
        except (SyntaxError, OSError):
            continue
    return results


def compress_symbols(symbols: list[SymbolInfo]) -> str:
    """Render a compact, token-efficient symbol map for LLM context."""
    lines: list[str] = []
    for s in symbols:
        doc_part = f" — {s.doc}" if s.doc else ""
        lines.append(f"{s.file}:{s.line}-{s.end_line} | {s.signature}{doc_part}")
    return "\n".join(lines)
