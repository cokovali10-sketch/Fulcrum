"""Incremental file-hash code indexer."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from pathlib import Path

from fulcrum.context_indexer import SKIP_DIRS, SymbolInfo, index_directory, index_python_file, index_regex_file, _RUST_RE, _GO_RE, _TS_RE


class IncrementalIndexer:
    """Caches file SHA-256 hashes and symbols to avoid full re-indexing."""

    def __init__(self, workspace: Path) -> None:
        self.workspace = workspace.resolve()
        self.cache_path = self.workspace / ".fulcrum" / "index_cache.json"
        self._hashes: dict[str, str] = {}
        self._symbols: dict[str, list[SymbolInfo]] = {}
        self._load_cache()

    def _load_cache(self) -> None:
        if not self.cache_path.exists():
            return
        try:
            data = json.loads(self.cache_path.read_text(encoding="utf-8"))
            self._hashes = data.get("hashes", {})
            for rel, items in data.get("symbols", {}).items():
                self._symbols[rel] = [SymbolInfo(**item) for item in items]
        except (json.JSONDecodeError, TypeError, KeyError):
            self._hashes = {}
            self._symbols = {}

    def _save_cache(self) -> None:
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "hashes": self._hashes,
            "symbols": {rel: [asdict(s) for s in syms] for rel, syms in self._symbols.items()},
        }
        self.cache_path.write_text(json.dumps(payload), encoding="utf-8")

    def update(self) -> tuple[int, int]:
        """Incrementally update index. Returns (reindexed_files, removed_files)."""
        seen: set[str] = set()
        reindexed = 0
        for file_path in sorted(self.workspace.rglob("*")):
            if not file_path.is_file() or any(p in SKIP_DIRS for p in file_path.parts):
                continue
            suffix = file_path.suffix.lower()
            if suffix not in {".py", ".rs", ".go", ".ts", ".tsx", ".js", ".jsx"}:
                continue
            rel = str(file_path.relative_to(self.workspace))
            seen.add(rel)
            digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
            if self._hashes.get(rel) == digest:
                continue
            self._hashes[rel] = digest
            try:
                if suffix == ".py":
                    self._symbols[rel] = index_python_file(file_path, base_dir=self.workspace)
                elif suffix == ".rs":
                    self._symbols[rel] = index_regex_file(file_path, _RUST_RE, base_dir=self.workspace)
                elif suffix == ".go":
                    self._symbols[rel] = index_regex_file(file_path, _GO_RE, base_dir=self.workspace)
                else:
                    self._symbols[rel] = index_regex_file(file_path, _TS_RE, base_dir=self.workspace)
                reindexed += 1
            except (SyntaxError, OSError):
                self._symbols[rel] = []

        removed = 0
        for rel in list(self._hashes.keys()):
            if rel not in seen:
                del self._hashes[rel]
                self._symbols.pop(rel, None)
                removed += 1

        self._save_cache()
        return reindexed, removed

    def all_symbols(self) -> list[SymbolInfo]:
        result: list[SymbolInfo] = []
        for syms in self._symbols.values():
            result.extend(syms)
        return result

    def find_symbol(self, query: str) -> list[SymbolInfo]:
        q = query.strip().lower()
        return [s for s in self.all_symbols() if q in s.name.lower()]
