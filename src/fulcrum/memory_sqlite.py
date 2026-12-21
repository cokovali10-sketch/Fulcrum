"""SQLite FTS5 persistent memory backend with namespaces and importance."""

from __future__ import annotations

import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SqliteMemoryEntry:
    id: int
    namespace: str
    key: str
    value: str
    tags: str
    importance: float
    created_at: float


class SqliteMemory:
    """Scalable SQLite + FTS5 memory store for AI agents."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(self.db_path))
        self._init_schema()

    def _init_schema(self) -> None:
        cur = self._conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                namespace TEXT NOT NULL DEFAULT 'default',
                key TEXT NOT NULL,
                value TEXT NOT NULL,
                tags TEXT NOT NULL DEFAULT '',
                importance REAL NOT NULL DEFAULT 0.5,
                created_at REAL NOT NULL
            )
            """
        )
        cur.execute(
            """
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts USING fts5(
                key, value, tags, content='memories', content_rowid='id'
            )
            """
        )
        cur.execute(
            """
            CREATE TRIGGER IF NOT EXISTS memories_ai AFTER INSERT ON memories BEGIN
                INSERT INTO memories_fts(rowid, key, value, tags)
                VALUES (new.id, new.key, new.value, new.tags);
            END;
            """
        )
        self._conn.commit()

    def remember(
        self,
        key: str,
        value: str,
        namespace: str = "default",
        tags: str = "",
        importance: float = 0.5,
    ) -> int:
        cur = self._conn.cursor()
        cur.execute(
            "INSERT INTO memories(namespace, key, value, tags, importance, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (namespace, key, value, tags, importance, time.time()),
        )
        self._conn.commit()
        return int(cur.lastrowid)

    def search(self, query: str, namespace: str | None = None, limit: int = 10) -> list[SqliteMemoryEntry]:
        cur = self._conn.cursor()
        if namespace:
            cur.execute(
                """
                SELECT m.id, m.namespace, m.key, m.value, m.tags, m.importance, m.created_at
                FROM memories m
                JOIN memories_fts f ON m.id = f.rowid
                WHERE memories_fts MATCH ? AND m.namespace = ?
                ORDER BY m.importance DESC, m.created_at DESC
                LIMIT ?
                """,
                (query, namespace, limit),
            )
        else:
            cur.execute(
                """
                SELECT m.id, m.namespace, m.key, m.value, m.tags, m.importance, m.created_at
                FROM memories m
                JOIN memories_fts f ON m.id = f.rowid
                WHERE memories_fts MATCH ?
                ORDER BY m.importance DESC, m.created_at DESC
                LIMIT ?
                """,
                (query, limit),
            )
        return [SqliteMemoryEntry(*row) for row in cur.fetchall()]

    def close(self) -> None:
        self._conn.close()
