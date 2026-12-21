"""Persistent JSONL episodic memory for AI agents."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass(frozen=True)
class MemoryEntry:
    key: str
    value: str
    tags: tuple[str, ...]
    timestamp: float


class AgentMemory:
    """Append-only JSONL memory store for cross-session agent notes."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def remember(self, key: str, value: str, tags: tuple[str, ...] = ()) -> MemoryEntry:
        entry = MemoryEntry(key=key, value=value, tags=tags, timestamp=time.time())
        with self.path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")
        return entry

    def load_all(self) -> list[MemoryEntry]:
        if not self.path.exists():
            return []
        entries: list[MemoryEntry] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            data = json.loads(line)
            entries.append(
                MemoryEntry(
                    key=data["key"],
                    value=data["value"],
                    tags=tuple(data.get("tags", ())),
                    timestamp=float(data.get("timestamp", 0.0)),
                )
            )
        return entries

    def recall(self, query: str) -> list[MemoryEntry]:
        q = query.strip().lower()
        return [
            e
            for e in self.load_all()
            if q in e.key.lower()
            or q in e.value.lower()
            or any(q in t.lower() for t in e.tags)
        ]
